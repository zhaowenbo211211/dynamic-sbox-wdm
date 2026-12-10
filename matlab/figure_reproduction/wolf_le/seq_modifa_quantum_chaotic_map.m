function Seq = seq_modifa_quantum_chaotic_map(x,y,z,r,seq_length)
%UNTITLED4 此处显示有关此函数的摘要
%   此处显示详细说明
zn1 = 0;

for i=1:1:1000
    
    [x,y,z,zn1] = modifa_quantum_chaotic_map(x,y,z,zn1,r);
    
end

for i=1:1:seq_length
    [x,y,z,zn1] = modifa_quantum_chaotic_map(x,y,z,zn1,r);
    Seq{1}(i)=x;
    Seq{2}(i)=y;
    Seq{3}(i)=z;
    
end




end

