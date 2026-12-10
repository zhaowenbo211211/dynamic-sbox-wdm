clear;
clc;

x = 1.1102112;

out_length = 8;

x1 = Convert_the_decimal_part_of_a_number_to_an_integer(x,out_length);
y = 2.2102112;



y1 = Convert_the_decimal_part_of_a_number_to_an_integer(y,out_length);
input_length = 8;

xy1 = Combine_data(x1,y1,input_length);

data_length=input_length*2;
binary_array=Data_to_Binary_Array(xy1,data_length);

array_length = data_length;
outdata = Binary_arry_to_Data(binary_array,array_length);


inputdata = outdata;

%low_length : finite precision
low_length=input_length;
outdata = Decompose_low_of_data(inputdata,low_length);


numbers = 2;
two_outdata = Decompose_data(inputdata,low_length,numbers);


bits_length=data_length;
shifts=3;
out_shift_bit_array = shift_for_high_dimesional_chaotic_system(binary_array,bits_length,shifts);


% 　The range of these numbers (x0,tx0 and tx1) : (0, p-1=2^low_length)




x0=5;
tx0=1;
tx1=2*x0;
init_array(1)=x0;
init_array(2)=tx0;
init_array(3)=tx1;

init_state = 1;
step_generator(bits_length,low_length,init_array,init_state);

for i=1:1:2000
    step_generator(bits_length,low_length,init_array,0);
end

k_length = 200;
for i=1:1:k_length
    kn(i) = i;
    k_array(i) = step_generator(bits_length,low_length,init_array,0);
end
plot(kn,k_array);
hold on;
plot(kn,k_array,'o');
clear kn;




x = 0.1512112145;
y = 0.4012213121;
z = 0.9012331921;
r = 0.1;
zn1=0;


[x,y,z,zn1] = modifa_quantum_chaotic_map(x,y,z,zn1,r);
[x,y,z,zn1] = modifa_quantum_chaotic_map(x,y,z,zn1,r);
out_length = 8;
x1 = Convert_the_decimal_part_of_a_number_to_an_integer(x,out_length);
y1 = Convert_the_decimal_part_of_a_number_to_an_integer(y,out_length);
z1 = Convert_the_decimal_part_of_a_number_to_an_integer(z,out_length);

input_length = 8;
xy1 = Combine_data(x1,y1,input_length);
xyz1 = Combine_data(xy1,z1,input_length);


bits_length=input_length*3;
shifts=step_generator(bits_length,low_length,init_array,0);
clear binary_array;
data_length=input_length*3;
binary_array=Data_to_Binary_Array(xyz1,data_length);
out_shift_bit_array = shift_for_high_dimesional_chaotic_system(binary_array,bits_length,shifts);
array_length = data_length;
outdata = Binary_arry_to_Data(out_shift_bit_array,array_length);


numbers = 3;
inputdata = outdata;
three_outdata = Decompose_data(inputdata,low_length,numbers);


bits_length = 10;
seq_length = 200;
Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,bits_length,seq_length);












