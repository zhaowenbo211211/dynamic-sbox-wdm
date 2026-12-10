
clear;
clc;

k = 64;
iend = 6;
for i=1:1:iend
    
    k1(i) = k;
    ls{i}=sprintf('$k1=k2=k3= %2d$',k);
    k = k+8;
    
    
end

for i=1:1:iend
  ok = scale_index_Interwining_logistic_k(k1(i));
end


xmin = 0;
xmax = 4;
ymin = 0.4;
ymax = 1;

axis([xmin xmax ymin ymax]);
xlabel('$\mu$','Interpreter','LaTex');
ylabel('$scale \quad index$','Interpreter','LaTex');


le = legend(ls);
set(le,'Interpreter','Latex');




