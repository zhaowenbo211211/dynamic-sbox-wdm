clear;
clc;

n=20000;
x0=0.5;
t = 1;
A_start=3.5;
A_inter=0.002;
A_end=3.99;
for A=A_start:A_inter:A_end




temp=0;
for i = 1:1:1000
   temp = A*x0*(1-x0);
    x0 = temp;
    
end
x0 = temp;
for i = 1:1:n
    inputseq(i) = A*x0*(1-x0);
    x0 = inputseq(i);
    
end

s0 = 2;
s1 = 18;
s_max = 50;

[scale_index,ok,Ss,Tt,scal]= db8_scaleindex(inputseq,s0,s1,s_max);
 S_index(t) = scale_index;
 t = t+1;

end
clear A;
A=A_start:A_inter:A_end;
plot(A,S_index);
title({'$(c) \quad logistic\quad map$'},'Interpreter','LaTex');
 xlabel('$a$','Interpreter','LaTex');
 ylabel('$scale \quad index$','Interpreter','LaTex');