function [xx,seq_prob_inter,seq_prob] = prob_dis(seq,t_start,t_end,len)
%UNTITLED8 此处显示有关此函数的摘要
%   此处显示详细说明

[xx,seq_k_inter] = init_k(t_start,t_end,len);
[~,seq_k] = init_k(t_start,t_end,len);
inter = (t_end - t_start)/len;

for i=1:1:length(seq)-1
    
    seq_inter(i) = abs(seq(i+1)-seq(i));
    
    
end


for i = 1:1:length(seq_inter)
    x = seq_inter(i);
    k = re_key(x,t_start,t_end,len);
    
    seq_k_inter(k) = seq_k_inter(k)+1;
    
    
    
    
end
for i = 1:1:length(seq)
    x = seq(i);
    k = re_key(x,t_start,t_end,len);
    
    seq_k(k) = seq_k(k)+1;
    
    
    
    
end





seq_prob_inter = seq_k_inter/length(seq_inter);
seq_prob= seq_k/length(seq);


end

