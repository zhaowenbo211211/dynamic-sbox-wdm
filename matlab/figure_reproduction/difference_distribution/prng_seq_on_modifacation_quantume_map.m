function prng_seq = prng_seq_on_modifacation_quantume_map(x0,y0,z0,r,bits_length,seq_length)
%UNTITLED2 此处显示有关此函数的摘要
%   此处显示详细说明


Seq=seq_modifa_quantum_chaotic_map_shift(x0,y0,z0,r,bits_length,seq_length,1);


for i=1:1:seq_length
   prng_seq{1}(i) = Seq{1}(i)*2^bits_length;
   prng_seq{2}(i) = Seq{2}(i)*2^bits_length;
   prng_seq{3}(i) = Seq{3}(i)*2^bits_length;
    
end



end

