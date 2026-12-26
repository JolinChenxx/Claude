// Diagnostic only. Near and far contributions for a symmetric ray. No change to repository code.
#include <cmath>
#include <vector>
extern "C" __declspec(dllexport) void transport(int nx,int nr,int nf,const double *ds,const double *k,const double *B,const double *dw,double *cell,double *img,const double *eff){
 std::vector<double> tr(nf),eps(nf);
 for(int i=0;i<nx;i++){
  std::fill(tr.begin(),tr.end(),1.);
  for(int j=0;j<2*nr;j++){
   int r=j<nr?nr-1-j:j-nr;
   double dx=ds[i*nr+r];if(dx==0)continue;
   double q=0;
   for(int l=0;l<nf;l++){
    double t=dx*k[r*nf+l];
    if(t==0)continue;
    double e=t<1.e-5?t*(1.-t*.5+t*t/6.):1.-std::exp(-t);
    q+=tr[l]*e*dw[l];tr[l]*=1.-e;
   }
   q*=B[r];cell[r]+=eff[i]*q;img[i]+=q;
  }
 }
}