clear;
clc;

seq_length=50000;

x = 0.135121121451234543673231238991254;
y = 0.024012213121123423535634234556655;
z = 0.153012331921112234234555223445455;
beta = 6.164868273656858473757377573337;
t = 1;
r = 3.99;

s0 = 2;
s1 = 20;
s_max = 50;

for p=4:2:64
  seq = seq_quantum_f_dis(x,y,z,r,beta,seq_length,p);

  [scale_index,ok,Ss,Tt,scal] = haar_scaleindex(seq,s0,s1,s_max);
  
  S_index(t) = scale_index;
  t = t+1;



end
pp = 4:2:64;
plot(pp,S_index,'x-r');
hold on;

clear;
clc;

seq_length=50000;
s0 = 2;
s1 = 20;
s_max = 50;

a = 3.8123235543636346666366356322345;
x = 0.3412345617635636536563636363568;
t = 1;
for p=4:2:64

 seq = seq_logistic_dis(x,a,seq_length,p);
 [scale_index,ok,Ss,Tt,scal] = haar_scaleindex(seq,s0,s1,s_max);
  
 S_index(t) = scale_index;
 t = t+1;


end
pp = 4:2:64;
plot(pp,S_index,'d-b');
hold on;


clear;
clc;

seq_length=50000;
s0 = 2;
s1 = 20;
s_max = 50;

a = 1.35;
b = 0.3;
x = 0.534243234;
y = 0.613242411;

t = 1;
for p=4:2:64

 seq = seq_henon_map_dis(x,y,a,b,seq_length,p);
 [scale_index,ok,Ss,Tt,scal] = haar_scaleindex(seq,s0,s1,s_max);
  
 S_index(t) = scale_index;
 t = t+1;

end

pp = 4:2:64;
plot(pp,S_index,'p-g');
hold on;


clear;
clc;
s0 = 2;
s1 = 20;
s_max = 50;

seq_length=50000;
x = 0.13512112145123454367323123899125;
y = 0.24012213121123423535634234556655;
z = 0.53012331921112234234555223445455;
r = 0.019933453234242823567882334455551;
t=1;
for p=4:2:64
  Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,p,seq_length,1);
  seq = Seq{1};
  [scale_index,ok,Ss,Tt,scal] = haar_scaleindex(seq,s0,s1,s_max);
  S_index(t) = scale_index;
  t = t+1;



end
pp = 4:2:64;
plot(pp,S_index,'h-r');
hold on;







xmin = 4;
xmax = 64;
ymin = 0.0;
ymax = 1;

axis([xmin xmax ymin ymax]);
leg = legend('$Digital \quad Quantum \quad chaotic \quad map$','$Digital \quad Logistic \quad map$','$Digital \quad Henon \quad map$','$Digital \quad improved \quad Quantum \quad chaotic \quad map$'); %  improved-map legend renamed
set(leg,'Interpreter','Latex');

xlabel('$bits$','Interpreter','LaTex');
ylabel('$scale \quad index$','Interpreter','LaTex');
