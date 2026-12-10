clear;
clc;

seq_length=30000;

x = 0.135234552345235532456546645;
y = 0.240452544444784545252235555;
z = 0.530224454366456465363445245;
t = 1;
for r=0.001:0.001:0.999

Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,8,seq_length,1);
  for j=1:1:3

    s0 = 2;
    s1 = 20;
    s_max = 50;

    [scale_index,ok,Ss,Tt,scal] = haar_scaleindex(Seq{j},s0,s1,s_max);
    S_index{j}(t) = scale_index;
    
    
  end
  t = t+1;
end

rr = 0.001:0.001:0.999;


plot(rr,S_index{1},'r');
hold on;
plot(rr,S_index{2},'g');
hold on;
plot(rr,S_index{3},'b');
hold on;

xlabel('$r$','Interpreter','LaTex');
ylabel('$scale \quad index$','Interpreter','LaTex');
le = legend('$x$','$y$','$z$');
set(le,'Interpreter','Latex');
    







