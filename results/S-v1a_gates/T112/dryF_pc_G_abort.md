# T112 dryF_pc_G abort (T110 build)

No rerun. MPI exit 1 on rank 2 at step 24584, RK stage 1. The last budget time is 62.49938 ns; the rank-0 step-24000 print is 61.828 ns.

The abort site is the PVTE `PrimToCons` guard in T110's `build_mpi/mappers.c:59`: `lip_g_pressure_temperature` rejected the primitive input at local (4,21), physical (12.75,4.625), then called `QUIT_PLUTO(1)`. The immediate path is not the G-5B post-source conserved-state guard. G-5A (predicate/mirror) and G-5E (limiter) can change reconstructed inputs upstream, but this log does not establish either as the cause. The failing rank reported zero rejected/table-edge/below/retry/depth counts; radial/axial PLM activity was nonzero.

## stdout.log
~~~text

job aborted:
[ranks] message

[0-1] terminated

[2] application aborted
aborting MPI_COMM_WORLD (comm=0x44000000), error 1, comm rank 2

[3-15] terminated

---- error analysis -----

[2] on DESKTOP-109C162
D:\sim_tools\T110\build_mpi\pluto.exe aborted the job. abort code 1

---- error analysis -----
~~~

## pluto.2.log
~~~text
> Amendment G rank=2 step=13900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=21723/70164/0
> Amendment G rank=2 step=14000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=21777/70434/0
step:14000; t = 4.7159e+001; dt = 2.1789e-003; 5.9 %
! lip vmax: step 14000 [i,j=3,116] |v|=2.715e+004 m/s vr=6.648e+003 vz=2.632e+004 rho=2.200e-002 T=5.170e+004
            [Mach = 16.569922, Nrkl = 15]
> Amendment G rank=2 step=14100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=21797/70908/0
> Writing file #19 (dbl) to disk...
> Amendment G rank=2 step=14200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=21851/71228/0
> Amendment G rank=2 step=14300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=21879/71698/0
> Amendment G rank=2 step=14400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=21909/72046/0
> Amendment G rank=2 step=14500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=21945/72336/0
> Amendment G rank=2 step=14600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=21973/72842/0
> Amendment G rank=2 step=14700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22011/73168/0
> Amendment G rank=2 step=14800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22043/73468/0
> Amendment G rank=2 step=14900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22069/73958/0
> Amendment G rank=2 step=15000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22107/74298/0
step:15000; t = 4.8787e+001; dt = 1.6051e-003; 6.1 %
! lip vmax: step 15000 [i,j=3,118] |v|=2.674e+004 m/s vr=6.152e+003 vz=2.603e+004 rho=2.217e-002 T=5.034e+004
            [Mach = 17.612393, Nrkl = 9]
> Amendment G rank=2 step=15100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22137/74676/0
> Amendment G rank=2 step=15200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22169/75084/0
> Amendment G rank=2 step=15300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22207/75422/0
> Amendment G rank=2 step=15400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22233/75821/0
> Amendment G rank=2 step=15500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22257/76267/0
> Amendment G rank=2 step=15600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22297/76627/0
> Amendment G rank=2 step=15700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22325/76965/0
> Writing file #20 (dbl) to disk...
> Amendment G rank=2 step=15800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22357/77339/0
> Amendment G rank=2 step=15900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22391/77635/0
> Amendment G rank=2 step=16000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22421/78007/0
step:16000; t = 5.0329e+001; dt = 1.5883e-003; 6.3 %
! lip vmax: step 16000 [i,j=3,127] |v|=2.593e+004 m/s vr=4.088e+003 vz=2.561e+004 rho=1.779e-002 T=6.088e+004
            [Mach = 16.645729, Nrkl = 13]
> Amendment G rank=2 step=16100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22445/78425/0
> Amendment G rank=2 step=16200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22477/78803/0
> Amendment G rank=2 step=16300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22513/79116/0
> Amendment G rank=2 step=16400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22541/79680/0
> Amendment G rank=2 step=16500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22565/80058/0
> Amendment G rank=2 step=16600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22595/80316/0
> Amendment G rank=2 step=16700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22629/80776/0
> Amendment G rank=2 step=16800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22649/81232/0
> Amendment G rank=2 step=16900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22671/81468/0
> Amendment G rank=2 step=17000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22701/81866/0
step:17000; t = 5.1857e+001; dt = 1.5954e-003; 6.5 %
! lip vmax: step 17000 [i,j=3,123] |v|=2.835e+004 m/s vr=6.025e+003 vz=2.770e+004 rho=1.507e-002 T=5.009e+004
            [Mach = 17.708384, Nrkl = 9]
> Amendment G rank=2 step=17100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22717/82324/0
> Amendment G rank=2 step=17200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22737/82614/0
> Amendment G rank=2 step=17300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22769/82898/0
> Amendment G rank=2 step=17400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22785/83458/0
> Writing file #21 (dbl) to disk...
> Amendment G rank=2 step=17500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22805/83940/0
> Amendment G rank=2 step=17600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22829/84076/0
> Amendment G rank=2 step=17700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22853/84604/0
> Amendment G rank=2 step=17800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22853/85150/0
> Amendment G rank=2 step=17900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22879/85348/0
> Amendment G rank=2 step=18000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22909/85532/0
step:18000; t = 5.3376e+001; dt = 1.5993e-003; 6.7 %
! lip vmax: step 18000 [i,j=3,129] |v|=2.812e+004 m/s vr=5.539e+003 vz=2.757e+004 rho=1.243e-002 T=5.280e+004
            [Mach = 13.174531, Nrkl = 13]
> Amendment G rank=2 step=18100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22925/86182/0
> Amendment G rank=2 step=18200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22925/86752/0
> Amendment G rank=2 step=18300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22953/86872/0
> Amendment G rank=2 step=18400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22981/87032/0
> Amendment G rank=2 step=18500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22997/87568/0
> Amendment G rank=2 step=18600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=22997/88302/0
> Amendment G rank=2 step=18700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23017/88612/0
> Amendment G rank=2 step=18800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23049/88696/0
> Amendment G rank=2 step=18900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23073/88984/0
> Amendment G rank=2 step=19000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23093/89510/0
step:19000; t = 5.4740e+001; dt = 1.2806e-003; 6.8 %
! lip vmax: step 19000 [i,j=3,130] |v|=2.866e+004 m/s vr=5.553e+003 vz=2.811e+004 rho=1.353e-002 T=5.263e+004
            [Mach = 14.394316, Nrkl = 17]
> Amendment G rank=2 step=19100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23117/90134/0
> Amendment G rank=2 step=19200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23149/90258/0
> Writing file #22 (dbl) to disk...
> Amendment G rank=2 step=19300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23197/90506/0
> Amendment G rank=2 step=19400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23229/90856/0
> Amendment G rank=2 step=19500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23285/91508/0
> Amendment G rank=2 step=19600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23309/91873/0
> Amendment G rank=2 step=19700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23357/92246/0
> Amendment G rank=2 step=19800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23405/92590/0
> Amendment G rank=2 step=19900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23405/93190/0
> Amendment G rank=2 step=20000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23453/93556/0
step:20000; t = 5.5948e+001; dt = 1.2637e-003; 7.0 %
! lip vmax: step 20000 [i,j=3,135] |v|=2.722e+004 m/s vr=4.826e+003 vz=2.679e+004 rho=1.072e-002 T=6.366e+004
            [Mach = 16.343415, Nrkl = 12]
> Amendment G rank=2 step=20100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23517/93742/0
> Amendment G rank=2 step=20200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23577/94199/0
> Amendment G rank=2 step=20300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23593/94751/0
> Amendment G rank=2 step=20400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23601/95823/0
> Amendment G rank=2 step=20500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23639/96151/0
> Amendment G rank=2 step=20600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23693/96431/0
> Amendment G rank=2 step=20700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23747/96803/0
> Amendment G rank=2 step=20800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23749/97315/0
> Amendment G rank=2 step=20900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23761/97807/0
> Amendment G rank=2 step=21000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23835/97975/0
step:21000; t = 5.7172e+001; dt = 1.2820e-003; 7.1 %
! lip vmax: step 21000 [i,j=3,129] |v|=2.561e+004 m/s vr=4.994e+003 vz=2.512e+004 rho=1.173e-002 T=5.159e+004
            [Mach = 13.622218, Nrkl = 14]
> Amendment G rank=2 step=21100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23913/98257/0
> Amendment G rank=2 step=21200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23947/98699/0
> Writing file #23 (dbl) to disk...
> Amendment G rank=2 step=21300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23973/99165/0
> Amendment G rank=2 step=21400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=23973/99633/0
> Amendment G rank=2 step=21500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24023/99847/0
> Amendment G rank=2 step=21600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24083/100069/0
> Amendment G rank=2 step=21700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24121/100591/0
> Amendment G rank=2 step=21800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24121/101117/0
> Amendment G rank=2 step=21900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24121/101591/0
> Amendment G rank=2 step=22000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24189/101849/0
step:22000; t = 5.8492e+001; dt = 1.5422e-003; 7.3 %
! lip vmax: step 22000 [i,j=3,131] |v|=2.529e+004 m/s vr=4.782e+003 vz=2.483e+004 rho=1.317e-002 T=5.344e+004
            [Mach = 14.229550, Nrkl = 20]
> Amendment G rank=2 step=22100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24253/102205/0
> Amendment G rank=2 step=22200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24253/102805/0
> Amendment G rank=2 step=22300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24253/103365/0
> Amendment G rank=2 step=22400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24263/103697/0
> Amendment G rank=2 step=22500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24329/103767/0
> Amendment G rank=2 step=22600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24377/104289/0
> Amendment G rank=2 step=22700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24377/104869/0
> Amendment G rank=2 step=22800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24377/105337/0
> Amendment G rank=2 step=22900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24425/105433/0
> Writing file #24 (dbl) to disk...
> Amendment G rank=2 step=23000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24473/105661/0
step:23000; t = 6.0123e+001; dt = 1.7720e-003; 7.5 %
! lip vmax: step 23000 [i,j=3,126] |v|=2.706e+004 m/s vr=5.581e+003 vz=2.648e+004 rho=2.340e-002 T=4.997e+004
            [Mach = 13.271062, Nrkl = 37]
> Amendment G rank=2 step=23100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24513/106329/0
> Amendment G rank=2 step=23200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24513/106917/0
> Amendment G rank=2 step=23300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24513/107225/0
> Amendment G rank=2 step=23400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24557/107229/0
> Amendment G rank=2 step=23500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24629/107527/0
> Amendment G rank=2 step=23600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24629/108231/0
> Amendment G rank=2 step=23700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24629/108781/0
> Amendment G rank=2 step=23800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24629/109081/0
> Amendment G rank=2 step=23900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24679/109081/0
> Amendment G rank=2 step=24000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24757/109297/0
step:24000; t = 6.1828e+001; dt = 1.7977e-003; 7.7 %
! lip vmax: step 24000 [i,j=3,137] |v|=2.830e+004 m/s vr=4.854e+003 vz=2.788e+004 rho=1.758e-002 T=5.313e+004
            [Mach = 12.167378, Nrkl = 35]
> Amendment G rank=2 step=24100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24757/110033/0
> Amendment G rank=2 step=24200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24757/110635/0
> Amendment G rank=2 step=24300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24757/111020/0
> Amendment G rank=2 step=24400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24757/111217/0
> Amendment G rank=2 step=24500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24757/111267/0
> Writing file #25 (dbl) to disk...
! Amendment G-1: rejecting PrimToCons input step=24584 stage=1 rho=1.2039140369171972 p=0.0052354775643024265  @step = 24584 (stage = 1); [i,j = 4, 21], [x1,x2 =  12.750000, 4.625000]
> Amendment G rank=2 step=24584 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=24757/111284/0
! Abort
~~~

## pluto.0.log
~~~text
  [ 0.00 sec ]
> Amendment G rank=0 step=14200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6834/101730/0
> Amendment G rank=0 step=14300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6842/102574/0
> Amendment G rank=0 step=14400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6842/102640/0
> Amendment G rank=0 step=14500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6892/102969/0
> Amendment G rank=0 step=14600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6894/103708/0
> Amendment G rank=0 step=14700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6894/103724/0
> Amendment G rank=0 step=14800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6940/104128/0
> Amendment G rank=0 step=14900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6954/104828/0
> Amendment G rank=0 step=15000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6954/104840/0
step:15000; t = 4.8787e+001; dt = 1.6051e-003; 6.1 %
! lip vmax: step 15000 [i,j=3,118] |v|=2.748e+004 m/s vr=1.770e+002 vz=2.748e+004 rho=2.350e-002 T=5.148e+004
! lip dt-limit: step 15000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.070e+001 T=4.737e+004 rhoe=1.350e+009 q=1.666e+019 dt_src=1.621e-011 s
            [Mach = 17.612393, Nrkl = 9]
> Amendment G rank=0 step=15100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6994/105254/0
> Amendment G rank=0 step=15200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6994/105972/0
> Amendment G rank=0 step=15300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=6994/106006/0
> Amendment G rank=0 step=15400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7038/106394/0
> Amendment G rank=0 step=15500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7038/107085/0
> Amendment G rank=0 step=15600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7038/107106/0
> Amendment G rank=0 step=15700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7086/107507/0
> Writing file #20 (dbl) to disk...
  [ 0.00 sec ]
> Amendment G rank=0 step=15800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7086/108263/0
> Amendment G rank=0 step=15900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7086/108275/0
> Amendment G rank=0 step=16000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7134/108573/0
step:16000; t = 5.0329e+001; dt = 1.5883e-003; 6.3 %
! lip vmax: step 16000 [i,j=3,122] |v|=2.674e+004 m/s vr=1.567e+002 vz=2.674e+004 rho=1.674e-002 T=5.250e+004
! lip dt-limit: step 16000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.144e+001 T=4.688e+004 rhoe=1.369e+009 q=1.706e+019 dt_src=1.605e-011 s
            [Mach = 16.645729, Nrkl = 13]
> Amendment G rank=0 step=16100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7134/109449/0
> Amendment G rank=0 step=16200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7134/109487/0
> Amendment G rank=0 step=16300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7174/109606/0
> Amendment G rank=0 step=16400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7174/110592/0
> Amendment G rank=0 step=16500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7174/110701/0
> Amendment G rank=0 step=16600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7186/110702/0
> Amendment G rank=0 step=16700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7214/111618/0
> Amendment G rank=0 step=16800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7214/111958/0
> Amendment G rank=0 step=16900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7214/111963/0
> Amendment G rank=0 step=17000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7250/112471/0
step:17000; t = 5.1857e+001; dt = 1.5954e-003; 6.5 %
! lip vmax: step 17000 [i,j=3,123] |v|=2.888e+004 m/s vr=1.715e+002 vz=2.888e+004 rho=1.592e-002 T=5.108e+004
! lip dt-limit: step 17000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.441e+001 T=4.909e+004 rhoe=1.646e+009 q=2.043e+019 dt_src=1.612e-011 s
            [Mach = 17.708384, Nrkl = 9]
> Amendment G rank=0 step=17100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7250/113189/0
> Amendment G rank=0 step=17200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7250/113197/0
> Amendment G rank=0 step=17300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7286/113237/0
> Amendment G rank=0 step=17400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7302/114322/0
> Writing file #21 (dbl) to disk...
  [ 0.00 sec ]
> Amendment G rank=0 step=17500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7302/114632/0
> Amendment G rank=0 step=17600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7302/114636/0
> Amendment G rank=0 step=17700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7362/114952/0
> Amendment G rank=0 step=17800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7362/116026/0
> Amendment G rank=0 step=17900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7362/116142/0
> Amendment G rank=0 step=18000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7362/116142/0
step:18000; t = 5.3376e+001; dt = 1.5993e-003; 6.7 %
! lip vmax: step 18000 [i,j=3,128] |v|=2.852e+004 m/s vr=1.571e+002 vz=2.852e+004 rho=1.345e-002 T=5.218e+004
! lip dt-limit: step 18000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.364e+001 T=4.874e+004 rhoe=1.583e+009 q=1.960e+019 dt_src=1.616e-011 s
            [Mach = 13.174531, Nrkl = 13]
> Amendment G rank=0 step=18100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7414/116425/0
> Amendment G rank=0 step=18200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7430/117540/0
> Amendment G rank=0 step=18300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7430/117709/0
> Amendment G rank=0 step=18400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7430/117731/0
> Amendment G rank=0 step=18500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7490/117892/0
> Amendment G rank=0 step=18600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7490/118973/0
> Amendment G rank=0 step=18700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7490/119239/0
> Amendment G rank=0 step=18800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7490/119252/0
> Amendment G rank=0 step=18900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7558/119365/0
> Amendment G rank=0 step=19000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7558/120526/0
step:19000; t = 5.4740e+001; dt = 1.2806e-003; 6.8 %
! lip vmax: step 19000 [i,j=3,131] |v|=2.912e+004 m/s vr=1.529e+002 vz=2.912e+004 rho=1.362e-002 T=5.414e+004
! lip dt-limit: step 19000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.304e+001 T=4.224e+004 rhoe=1.237e+009 q=1.913e+019 dt_src=1.293e-011 s
            [Mach = 14.394316, Nrkl = 17]
> Amendment G rank=0 step=19100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7558/120993/0
> Amendment G rank=0 step=19200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7558/121010/0
> Writing file #22 (dbl) to disk...
  [ 0.00 sec ]
> Amendment G rank=0 step=19300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7626/121015/0
> Amendment G rank=0 step=19400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7630/121845/0
> Amendment G rank=0 step=19500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7630/122809/0
> Amendment G rank=0 step=19600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7630/122850/0
> Amendment G rank=0 step=19700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7630/122869/0
> Amendment G rank=0 step=19800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7714/123019/0
> Amendment G rank=0 step=19900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7714/124113/0
> Amendment G rank=0 step=20000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7714/125000/0
step:20000; t = 5.5948e+001; dt = 1.2637e-003; 7.0 %
! lip vmax: step 20000 [i,j=3,136] |v|=2.756e+004 m/s vr=1.325e+002 vz=2.756e+004 rho=1.063e-002 T=6.443e+004
! lip dt-limit: step 20000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.354e+001 T=4.139e+004 rhoe=1.221e+009 q=1.913e+019 dt_src=1.276e-011 s
            [Mach = 16.343415, Nrkl = 12]
> Amendment G rank=0 step=20100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7714/125163/0
> Amendment G rank=0 step=20200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7718/125231/0
> Amendment G rank=0 step=20300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7808/125398/0
> Amendment G rank=0 step=20400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7810/126585/0
> Amendment G rank=0 step=20500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7810/127198/0
> Amendment G rank=0 step=20600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7810/127250/0
> Amendment G rank=0 step=20700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7810/127258/0
> Amendment G rank=0 step=20800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7878/127396/0
> Amendment G rank=0 step=20900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7922/128534/0
> Amendment G rank=0 step=21000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7922/129282/0
step:21000; t = 5.7172e+001; dt = 1.2820e-003; 7.1 %
! lip vmax: step 21000 [i,j=3,129] |v|=2.616e+004 m/s vr=1.403e+002 vz=2.616e+004 rho=1.249e-002 T=5.066e+004
! lip dt-limit: step 21000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.361e+001 T=4.138e+004 rhoe=1.223e+009 q=1.890e+019 dt_src=1.295e-011 s
            [Mach = 13.622218, Nrkl = 14]
> Amendment G rank=0 step=21100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7922/129325/0
> Amendment G rank=0 step=21200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7922/129362/0
> Writing file #23 (dbl) to disk...
  [ 0.00 sec ]
> Amendment G rank=0 step=21300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=7976/129403/0
> Amendment G rank=0 step=21400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8026/130270/0
> Amendment G rank=0 step=21500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8026/131343/0
> Amendment G rank=0 step=21600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8026/131601/0
> Amendment G rank=0 step=21700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8026/131649/0
> Amendment G rank=0 step=21800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8062/131706/0
> Amendment G rank=0 step=21900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8110/132285/0
> Amendment G rank=0 step=22000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8110/133499/0
step:22000; t = 5.8492e+001; dt = 1.5422e-003; 7.3 %
! lip vmax: step 22000 [i,j=3,131] |v|=2.567e+004 m/s vr=1.341e+002 vz=2.567e+004 rho=1.354e-002 T=5.154e+004
! lip dt-limit: step 22000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.266e+001 T=4.375e+004 rhoe=1.288e+009 q=1.653e+019 dt_src=1.558e-011 s
            [Mach = 14.229550, Nrkl = 20]
> Amendment G rank=0 step=22100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8110/133723/0
> Amendment G rank=0 step=22200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8110/133805/0
> Amendment G rank=0 step=22300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8150/133872/0
> Amendment G rank=0 step=22400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8182/134775/0
> Amendment G rank=0 step=22500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8182/135869/0
> Amendment G rank=0 step=22600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8182/135950/0
> Amendment G rank=0 step=22700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8182/136026/0
> Amendment G rank=0 step=22800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8246/136087/0
> Amendment G rank=0 step=22900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8250/137249/0
> Writing file #24 (dbl) to disk...
  [ 0.00 sec ]
> Amendment G rank=0 step=23000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8250/138078/0
step:23000; t = 6.0123e+001; dt = 1.7720e-003; 7.5 %
! lip vmax: step 23000 [i,j=3,126] |v|=2.782e+004 m/s vr=1.575e+002 vz=2.782e+004 rho=2.413e-002 T=5.205e+004
! lip dt-limit: step 23000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.384e+001 T=5.093e+004 rhoe=1.710e+009 q=1.910e+019 dt_src=1.790e-011 s
            [Mach = 13.271062, Nrkl = 37]
> Amendment G rank=0 step=23100 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8250/138190/0
> Amendment G rank=0 step=23200 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8250/138300/0
> Amendment G rank=0 step=23300 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8322/138393/0
> Amendment G rank=0 step=23400 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8322/139666/0
> Amendment G rank=0 step=23500 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8322/140456/0
> Amendment G rank=0 step=23600 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8322/140555/0
> Amendment G rank=0 step=23700 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8322/140656/0
> Amendment G rank=0 step=23800 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8366/140700/0
> Amendment G rank=0 step=23900 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8402/141776/0
> Amendment G rank=0 step=24000 rejected=0 table_edge=0 below=0 retries=0 depth=0 plm=8402/142912/0
step:24000; t = 6.1828e+001; dt = 1.7977e-003; 7.7 %
! lip vmax: step 24000 [i,j=3,136] |v|=2.883e+004 m/s vr=1.363e+002 vz=2.883e+004 rho=1.835e-002 T=5.312e+004
! lip dt-limit: step 24000 kind 2 (1 wall 2 heat/rad 3 mass 4 vapour) [i,j=3,3] rho=2.752e+001 T=4.896e+004 rhoe=1.817e+009 q=2.002e+019 dt_src=1.816e-011 s
            [Mach = 12.167378, Nrkl = 35]
~~~

