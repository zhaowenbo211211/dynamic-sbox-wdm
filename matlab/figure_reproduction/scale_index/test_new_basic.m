clear;
clc;

x = 0.760211283848747284821843827;
y = 0.877758858995923959239995997;
z = 0.390995999593959493959292957;

data_length = 4;
x_array = new_convert_decimal_to_bin_array(x,data_length);
y_array = new_convert_decimal_to_bin_array(y,data_length);
z_array = new_convert_decimal_to_bin_array(z,data_length);

xy_array = new_combin_bin_array(x_array,y_array);
xyz_array = new_combin_bin_array(xy_array,z_array);

xyz_dec_array = new_decompose_array(xyz_array,data_length);

z_dec_array = xyz_dec_array{1};
y_dec_array = xyz_dec_array{2};
x_dec_array = xyz_dec_array{3};

xx = new_convert_bin_array_to_decimal(x_dec_array,data_length);
yy = new_convert_bin_array_to_decimal(y_dec_array,data_length);
zz = new_convert_bin_array_to_decimal(z_dec_array,data_length);




x0=5;
tx0=1;
tx1=2*x0;
init_array(1)=x0;
init_array(2)=tx0;
init_array(3)=tx1;


init_state = 1;
all_length = data_length*3;
step_generator(all_length,data_length,init_array,init_state);

for i=1:1:2000
    step_generator(all_length,data_length,init_array,0);
end

k_length = 200;
for i=1:1:k_length
    kn(i) = i;
    k_array(i) = step_generator(all_length,data_length,init_array,0);
end
plot(kn,k_array);
hold on;
plot(kn,k_array,'o');


clear;
clc;
x = 0.13512112145123454367323123899125;
y = 0.24012213121123423535634234556655;
z = 0.53012331921112234234555223445455;
r = 0.3993345323424282356788233445555;


seq_length = 10000;


Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,8,seq_length,1);

