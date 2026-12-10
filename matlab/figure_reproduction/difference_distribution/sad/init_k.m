function [xx,seq_k] = init_k(t_start,t_end,len)
%UNTITLED4 此处显示有关此函数的摘要
%   此处显示详细说明
inter = (t_end-t_start)/len;

t = 1;
for s = (t_start+inter):inter:t_end
   seq_k(t) = 0;
   xx(t) = s;
   t = t+1;
    
end




end

