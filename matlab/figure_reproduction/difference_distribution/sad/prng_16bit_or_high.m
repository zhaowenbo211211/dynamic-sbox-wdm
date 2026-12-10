function out_prng = prng_16bit_or_high(input_seq,bits_length)
%UNTITLED3 此处显示有关此函数的摘要
%   此处显示详细说明
out_prng{1}=input_seq{1}*2^bits_length;
out_prng{2}=input_seq{2}*2^bits_length;
out_prng{3}=input_seq{3}*2^bits_length;
end