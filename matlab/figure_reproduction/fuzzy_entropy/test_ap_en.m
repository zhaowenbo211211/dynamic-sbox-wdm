clear;
clc;


k = 0.2;
m0 = 2;
x = 0.123423587;
b = 0.11234231;
seq_length = 2424;
t = 1;
for p=4:2:64

seq = plcw_seq_dis(x,b,seq_length,p);
 app_e(t)= approximate_entropy(seq,k,m0);
 pp(t) = p;
 
 t = t+1;


end

plot(pp,app_e,'o-r');
hold on;



clear;
clc;


k = 0.2;
m0 = 2;

x = 0.123423587;
b = 0.11234231;

u = 5.123434;
v = 4.345666;
z = 4.349456;


seq_length = 2424;
t = 1;
for p=4:2:64

 seq = seq_on_liu_plcw_dis(x,b,u,v,z,seq_length,p);
 app_e(t)= approximate_entropy(seq,k,m0);
 pp(t) = p;
 
 t = t+1;


end

plot(pp,app_e,'*-b');
hold on;


clear;
clc;


k = 0.2;
m0 = 2;

x = 0.123423587;
b = 0.11234231;
seq_length = 2424;
t = 1;
for p=4:2:64

seq =  plcw_seq(x,b,seq_length);
 app_e(t)= approximate_entropy(seq,k,m0);
 pp(t) = p;
 
 t = t+1;


end

plot(pp,app_e,'x-g');
hold on;
leg = legend('$Digital \quad PLCW$','$Digital \quad Liu \_ PLCW$','$PLCW$');
set(leg,'Interpreter','Latex');
yl = ylabel('$AE$');
set(yl,'Interpreter','Latex');
xl = xlabel('$bits$');
set(xl,'Interpreter','Latex');



