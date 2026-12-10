clear;
clc;
x = 0.013512112145123454367323123899125;
y = 0.024012213121123423535634234556655;
z = 0.0153012331921112234234555223445455;
p = 8;
seq_length = 2424;
m0 = 2;
k = 0.2;
t = 1;

for r=0.001:0.05:0.999
    
  Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,p,seq_length,1);
  for j=1:1:3
    
      app_e{j}(t) = Fuzz_En(Seq{j},m0,k);
  end
  rr(t) = r;
  t = t+1;
    
    
end

plot(rr,app_e{1},'h-r');
hold on;
plot(rr,app_e{2},'d-g');
hold on;
plot(rr,app_e{1},'s-b');
hold on;

leg = legend('$x$','$y$','$z$');
set(leg,'Interpreter','Latex');
yl = ylabel('$FE$');
set(yl,'Interpreter','Latex');
xl = xlabel('$r$');
set(xl,'Interpreter','Latex');

