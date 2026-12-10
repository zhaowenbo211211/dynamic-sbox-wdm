function Seq = seq_modifa_quantum_chaotic_map_shift(x,y,z,r,bits_length,seq_length,init_state)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明
% save x,y,z r as balance point (0,0,0)
persistent x_save;
persistent y_save;
persistent z_save;
if(init_state == 1)  
  x_save = x;
  y_save = y;
  z_save = z;
end
%for step_generator init
x0=5;
tx0=1;
tx1=2*x0;
init_array(1)=x0;
init_array(2)=tx0;
init_array(3)=tx1;
numbers = 3;
all_bits_lengths = bits_length*numbers;
step_generator(all_bits_lengths,bits_length,init_array,1);

%for modifa_quantum_chaotic_map init
zn1=0;
r = digital_on_device_with_finite_precision(r,bits_length);

x = digital_on_device_with_finite_precision(x,bits_length);
y = digital_on_device_with_finite_precision(y,bits_length);
z = digital_on_device_with_finite_precision(z,bits_length);
zn1 = digital_on_device_with_finite_precision(zn1,bits_length);

if(init_state == 1)
 for i=1:1:1000
    
  [x,y,z,zn1] = modifa_quantum_chaotic_map(x,y,z,zn1,r);
  zn1 = digital_on_device_with_finite_precision(zn1,bits_length);  
  
  x_array = new_convert_decimal_to_bin_array(x,bits_length);
  y_array = new_convert_decimal_to_bin_array(y,bits_length);
  z_array = new_convert_decimal_to_bin_array(z,bits_length);

  xy_array = new_combin_bin_array(x_array,y_array);
  binary_array = new_combin_bin_array(xy_array,z_array);
  
  
  
  shifts = step_generator(all_bits_lengths,bits_length,init_array,0);
  
  out_shift_bit_array = shift_for_high_dimesional_chaotic_system(binary_array,all_bits_lengths,shifts);
  xyz_dec_array = new_decompose_array(out_shift_bit_array,bits_length);
  
  %z,y,x
  z_dec_array = xyz_dec_array{1};
  y_dec_array = xyz_dec_array{2};
  x_dec_array = xyz_dec_array{3};
  
  
  x = new_convert_bin_array_to_decimal(x_dec_array,bits_length);
  y = new_convert_bin_array_to_decimal(y_dec_array,bits_length);
  z = new_convert_bin_array_to_decimal(z_dec_array,bits_length);
  
  
  x = digital_on_device_with_finite_precision(x,bits_length);
  y = digital_on_device_with_finite_precision(y,bits_length);
  z = digital_on_device_with_finite_precision(z,bits_length);
  
  
  
   
 end
end

for i=1:1:seq_length
    
  if(x==0 && y==0 && z==0)
     temp_x =  step_generator(all_bits_lengths,bits_length,init_array,0)/all_bits_lengths+x_save;
     temp_y =  step_generator(all_bits_lengths,bits_length,init_array,0)/all_bits_lengths+y_save;
     temp_z =  step_generator(all_bits_lengths,bits_length,init_array,0)/all_bits_lengths+z_save;
     
     x_save = mod(temp_x,1);
     y_save = mod(temp_y,1);
     z_save = mod(temp_z,1);
     
     x = digital_on_device_with_finite_precision(x_save,bits_length);
     y = digital_on_device_with_finite_precision(y_save,bits_length);
     z = digital_on_device_with_finite_precision(z_save,bits_length);
      
  end
  
  Seq{1}(i) = x;
  Seq{2}(i) = y;
  Seq{3}(i) = z;
  
  
  
  
  
  [x,y,z,zn1] = modifa_quantum_chaotic_map(x,y,z,zn1,r);
  
  
  
  
  
  
  zn1 = digital_on_device_with_finite_precision(zn1,bits_length);  
  
  x_array = new_convert_decimal_to_bin_array(x,bits_length);
  y_array = new_convert_decimal_to_bin_array(y,bits_length);
  z_array = new_convert_decimal_to_bin_array(z,bits_length);

  xy_array = new_combin_bin_array(x_array,y_array);
  binary_array = new_combin_bin_array(xy_array,z_array);
  
  
  
  shifts = step_generator(all_bits_lengths,bits_length,init_array,0);
  
  out_shift_bit_array = shift_for_high_dimesional_chaotic_system(binary_array,all_bits_lengths,shifts);
  xyz_dec_array = new_decompose_array(out_shift_bit_array,bits_length);
  
  %z,y,x
  z_dec_array = xyz_dec_array{1};
  y_dec_array = xyz_dec_array{2};
  x_dec_array = xyz_dec_array{3};
  
  
  x = new_convert_bin_array_to_decimal(x_dec_array,bits_length);
  y = new_convert_bin_array_to_decimal(y_dec_array,bits_length);
  z = new_convert_bin_array_to_decimal(z_dec_array,bits_length);
  
  
  x = digital_on_device_with_finite_precision(x,bits_length);
  y = digital_on_device_with_finite_precision(y,bits_length);
  z = digital_on_device_with_finite_precision(z,bits_length);
  
 
    
  
  
    
    
end






end

