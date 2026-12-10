function k = re_key(x,t_start,t_end,len)
%UNTITLED3 此处显示有关此函数的摘要
%   此处显示详细说明

inter = (t_end - t_start)/len;

    k=1;
for t=(t_start+inter):inter:t_end
    if( x <= t)
        
        break;
    else
        k = k+1;
    end
    
    
    
end




end

