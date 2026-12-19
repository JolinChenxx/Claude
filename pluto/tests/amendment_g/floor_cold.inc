int floor_cold_fixture(Data *data, timeStep *dts, Grid *grid)
{
  extern int floor_cold_reference(const LipFloorPVTE *, const LipFloorState *, double,
                                  LipFloorResult *, double *);
  lip_init();
  g_time = 0.0;
  g_stepNumber = 0;
  g_inputParam[CROWN_ON] = 0.0;
  g_inputParam[SRC_ON] = 0.0;
  g_inputParam[COND_SIG] = 0.0;
  g_inputParam[E_PULSE] = 0.0;
  g_inputParam[DROP_M] = 0.0;
  g_inputParam[DROP_A0] = 0.0;
  g_inputParam[BD_ON] = 0.0;
  g_inputParam[T_FLOOR] = 293.15;
  const int i = IBEG, j = JBEG, k = KBEG;
  const double density = 1.0, fraction = 0.1, initial = 200.0, surface = 293.15;
  const double radius = grid->x[IDIR][i]*LIP_LEN_SI;
  const double ts_table = lip_src_get(&lip_src,s_Ts,0.0,radius);
  if (!isfinite(ts_table) || fmax(g_inputParam[T_AMB],ts_table) != surface) {
    print("cold fixture Ts mismatch: %.17g ambient=%.17g\n",ts_table,g_inputParam[T_AMB]);
    return 1;
  }
  double v[NVAR] = {0.0};
  v[RHO] = density/LIP_RHO_SI; v[TRC] = fraction;
  v[PRS] = lip_eos_p(&lip_eos,density,initial,fraction)/LIP_PRS_SI;
  for (int nv=0;nv<NVAR;nv++) data->Vc[nv][k][j][i] = v[nv];
  const double internal = density*lip_eos_e(&lip_eos,density,lip_T_from_prim(v),fraction);
  const LipFloorState entry = {{density,density*fraction,0.0,0.0,internal}};
  LipFloorPVTE floor = {0};
  floor.dz = grid->dx[JDIR][j]*LIP_LEN_SI;
  floor.surface_temperature = surface;
  floor.wall_enabled = 1;
  floor.conductivity_field = i_kappa;
  floor.radiation_field = i_nec;
  double temperature, validated_internal;
  LipFloorRates rates = {0};
  if (lip_floor_pvte_validate(&floor,&entry,&temperature,&validated_internal) ||
      lip_floor_pvte_rates(&floor,&entry,temperature,validated_internal,&rates)) return 1;
  const double dt = 0.01*rates.wall_time/LIP_TIME_SI;
  LipFloorResult result;
  double final_temperature;
  if (floor_cold_reference(&floor,&entry,dt*LIP_TIME_SI,&result,&final_temperature)) return 1;
  if (!(result.transfer[LIP_FLOOR_WALL] > 0.0) || result.transfer[LIP_FLOOR_RAD] != 0.0 ||
      result.transfer[LIP_FLOOR_MASS] != 0.0 || result.transfer[LIP_FLOOR_LASER] != 0.0 ||
      !(final_temperature > initial && final_temperature < surface)) return 1;
  LipSource(data,dt,dts,grid);
  double actual[NVAR];
  for (int nv=0;nv<NVAR;nv++) actual[nv] = data->Vc[nv][k][j][i];
  const double outer_t = lip_T_from_prim(actual);
  const double outer_energy = density*lip_eos_e(&lip_eos,density,outer_t,fraction);
  const double dr = grid->dx[IDIR][i]*LIP_LEN_SI;
  const double volume = 2.0*CONST_PI*radius*dr*floor.dz;
  const double residual = (outer_energy-internal)*volume+B[8];
  const double other = B[1]+fabs(B[4])+fabs(B[6])+fabs(B[7]);
  print("cold H=%.17g T0=%.17g Ts=%.17g T=%.17g outer_T=%.17g wall_J_m3=%.17g target_J=%.17g closure_J=%.17g other=%.17g\n",
        dt*LIP_TIME_SI,temperature,surface,final_temperature,outer_t,
        result.transfer[LIP_FLOOR_WALL],B[8],residual,other);
  return !(outer_t>initial && outer_t<surface && B[8]<0.0 &&
           fabs(outer_t-final_temperature)<=1e-12*final_temperature &&
           fabs(residual)<=1e-12*(volume*(outer_energy+internal)+fabs(B[8])) &&
           q_las[j][i]==0.0 && q_rad[j][i]==0.0 && B[6]==0.0 && B[7]==0.0);
}
