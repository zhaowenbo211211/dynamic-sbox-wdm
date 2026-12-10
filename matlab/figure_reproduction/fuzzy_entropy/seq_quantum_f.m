function seq = seq_quantum_f(x,y,z,r,beta,seq_length)
%UNTITLED2 此处显示有关此函数的摘要
%   此处显示详细说明
ebeta = exp(-beta);
e2beta = exp(-2*beta);

for i=1:1:1000
    
    [x,y,z] = quantum_f(x,y,z,r,ebeta,e2beta);
    
end

for i=1:1:seq_length
  seq(i) = x;  
  [x,y,z] = quantum_f(x,y,z,r,ebeta,e2beta); 
    
    
end







end

