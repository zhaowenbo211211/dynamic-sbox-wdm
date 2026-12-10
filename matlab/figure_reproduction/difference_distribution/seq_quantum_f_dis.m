function seq = seq_quantum_f_dis(x,y,z,r,beta,seq_length,p)
%UNTITLED2 此处显示有关此函数的摘要
%   此处显示详细说明
ebeta = exp(-beta);
ebeta = mydis(ebeta,p);

e2beta = exp(-2*beta);
e2beta = mydis(e2beta,p);
r = mydis(r,p);
x = mydis(x,p);
y = mydis(y,p);
z = mydis(y,p);

for i=1:1:1000
    
    [x,y,z] = quantum_f(x,y,z,r,ebeta,e2beta);
    x = mydis(x,p);
    y = mydis(y,p);
    z = mydis(y,p);
end

for i=1:1:seq_length
  seq(i) = x;  
  [x,y,z] = quantum_f(x,y,z,r,ebeta,e2beta); 
   x = mydis(x,p);
   y = mydis(y,p);
   z = mydis(y,p);
    
end






end

