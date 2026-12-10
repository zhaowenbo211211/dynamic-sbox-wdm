clear;
clc;

seq_length=30000;

x = 0.135234552345235532456546645;
y = 0.240452544444784545252235555;
z = 0.530224454366456465363445245;
t = 1;
r = 0.001;
for p=4:2:64

Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,p,seq_length,1);
  for j=1:1:3

    s0 = 2;
    s1 = 20;
    s_max = 50;

    [scale_index,ok,Ss,Tt,scal] = haar_scaleindex(Seq{j},s0,s1,s_max);
    S_index{j}(t) = scale_index;
    
    
  end
  t = t+1;
end

pp = 4:2:64;


plot(pp,S_index{1},'o-r');
hold on;
plot(pp,S_index{2},'s-g');
hold on;
plot(pp,S_index{3},'h-b');
hold on;

xmin = 4;
xmax = 64;
ymin = 0.5;
ymax = 1;

axis([xmin xmax ymin ymax]);


xlabel('$bits$','Interpreter','LaTex');
ylabel('$scale \quad index$','Interpreter','LaTex');
le = legend('$x$','$y$','$z$');
set(le,'Interpreter','Latex');