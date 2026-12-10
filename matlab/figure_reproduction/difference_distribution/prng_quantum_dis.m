function prng_seq = prng_quantum_dis(x,y,z,r,beta,seq_length,bits_length)
%   prng_seq 由 bits_length 长的数构成
%   
    seq = seq_quantum_f_dis(x,y,z,r,beta,seq_length,bits_length);
    prng_seq = floor(seq*2^bits_length);





end