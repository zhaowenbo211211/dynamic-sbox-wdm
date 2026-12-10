function output_bit_array = shift_for_high_dimesional_chaotic_system(input_bit_array,bits_length,shifts)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明

output_bit_array=zeros(1,bits_length);
p = bits_length;

k = shifts;
new_point = k+1;
if(k+1 > p)
    new_point = 1;
    
end

for old_point=1:1:p
    output_bit_array(new_point) = input_bit_array(old_point);
    new_point = new_point+1;
    if(new_point > p)
        new_point = 1;
        
    end
end


end

