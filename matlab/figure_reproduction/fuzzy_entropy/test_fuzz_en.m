

clear;
clc;
m0 = 2;
k = 0.2;

x = 0.135121121451234543673231238991254;
y = 0.024012213121123423535634234556655;
z = 0.153012331921112234234555223445455;
r = 3.99;

beta = 6.164868273656858473757377573337;
seq_length = 2424;
t = 1;
for p=4:2:64

 seq = seq_quantum_f_dis(x,y,z,r,beta,seq_length,p);
 app_e(t)= Fuzz_En(seq,m0,k);
 pp(t) = p;
 
 t = t+1;


end

plot(pp,app_e,'x-r');
hold on;










clear;
clc;

a = 3.8123235543636346666366356322345;
x = 0.3412345617635636536563636363568;
seq_length = 2424;
m0 = 2;
k = 0.2;

t = 1;
for p=4:2:64

seq = seq_logistic_dis(x,a,seq_length,p);
 app_e(t)= Fuzz_En(seq,m0,k);
 pp(t) = p;
 
 t = t+1;


end

plot(pp,app_e,'d-b');
hold on;



clear;
clc;

a = 1.35;
b = 0.3;



seq_length = 2424;
m0 = 2;
k = 0.2;
x = 0.534243234;
y = 0.613242411;

t = 1;
for p=4:2:64

seq = seq_henon_map_dis(x,y,a,b,seq_length,p);
 app_e(t)= Fuzz_En(seq,m0,k);
 pp(t) = p;
 
 t = t+1;


end

plot(pp,app_e,'p-g');
hold on;


clear;
clc;
x = 0.13512112145123454367323123899125;
y = 0.24012213121123423535634234556655;
z = 0.53012331921112234234555223445455;
r = 0.019933453234242823567882334455551;


seq_length = 2424;
m0 = 2;
k = 0.2;

t = 1;
for p=4:2:64
  Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,p,seq_length,1);
  seq = Seq{1};
  app_e(t) = Fuzz_En(seq,m0,k);
  pp(t) = p;
  t = t+1;
end
plot(pp,app_e,'h-r');
hold on;




leg = legend('$Digital \quad Quantum \quad chaotic \quad map$','$Digital \quad Logistic \quad map$','$Digital \quad Henon \quad map$','$Digital \quad Modification \quad of  \quad Quantum \quad chaotic \quad map$');
set(leg,'Interpreter','Latex');
yl = ylabel('$FE$');
set(yl,'Interpreter','Latex');
xl = xlabel('$bits$');
set(xl,'Interpreter','Latex');