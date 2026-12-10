function out_array = new_decompose_array(inputarray,data_length)
%UNTITLED7 此处显示有关此函数的摘要
%   此处显示详细说明

count = length(inputarray)/data_length;
k=1;
for i=1:1:count
    for j=1:1:data_length
        out_array{i}(j)=inputarray(k);
        k = k+1;
        
    end
        
    
    
end





end

