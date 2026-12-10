clear;
clc;

n=40000;
x0=0.5;
t = 1;
A_start=3.5;
A_inter=0.0005;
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
s1 = 20;
s_max = 50;

[scale_index,ok,Ss,Tt,scal] = haar_scaleindex(inputseq,s0,s1,s_max);
 S_index(t) = scale_index;
 t = t+1;

end
clear A;
A=A_start:A_inter:A_end;
plot(A,S_index,'b');

xlabel('$a$','Interpreter','LaTex');
ylabel('$Scale \quad index$','Interpreter','LaTex');

xmin = 3.49;
xmax = 4.0;
ymin = 0;
ymax = 1;

axis([xmin xmax ymin ymax]);
