clear;
clc;
% henon
n=30000;
x0=0.1;
y0=0.1;
b = 0.3;
t = 1;
A_start=1;
A_inter=0.0005;
A_end=1.4;
for A=A_start:A_inter:A_end




temp=0;
for i = 1:1:1000
  x1=1- A*x0^2+y0;
  y1=b*x0;
  x0=x1;
  y0=y1;
    
end

for i = 1:1:n
    inputseq(i) = 1- A*x0^2+y0;
    y1=b*x0;
    x0 = inputseq(i);
    y0=y1;
    
end

s0 = 2;
s1 = 20;
s_max = 50;

[scale_index,ok,Ss,Tt,scal] = haar_scaleindex(inputseq,s0,s1,s_max);
 S_index(t) = scale_index;
 t = t+1;

end
clear A;
A=A_start:A_inter:A_end;
plot(A,S_index);
 xlabel('$a$','Interpreter','LaTex');
 ylabel('$scale \quad index$','Interpreter','LaTex');