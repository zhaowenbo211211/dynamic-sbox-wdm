function out_bin_array = new_combin_bin_array(x_array,y_array)
%UNTITLED6 此处显示有关此函数的摘要
%   此处显示详细说明

len1=length(x_array);
len2=length(y_array);
for i=1:1:len2
    
    
    out_bin_array(i) = y_array(i);
      
end
j=1;
for i=len2+1:1:len1+len2
    
    
    out_bin_array(i) = x_array(j);
    j = j+1;
      
end


end

