function [sbox, point] = swapColumnRow(sbox, stream, point, swapTimes)
% Legacy swap_column_row: lay the 1x256 box into a 16x16 matrix row-major,
% then for each round swap one row pair (over columns 1:8) and one column
% pair (over rows 1:8) inside the top-left 8x8 block. Consumes 4*swapTimes
% stream words. Selecting the same row/column is allowed (a no-op swap).
validateattributes(sbox, {'double'}, {'vector','numel',256,'integer','nonnegative','finite'});
validateattributes(stream, {'double'}, {'vector','integer','nonnegative','finite'});
validateattributes(point, {'double'}, {'scalar','integer','positive','finite'});
validateattributes(swapTimes, {'double'}, {'scalar','integer','nonnegative','finite'});
M = reshape(sbox, 16, 16).';   % row-major: M(i,j) = sbox((i-1)*16+j)
for t = 1:swapTimes
    c1 = mod(stream(point), 8) + 1;   point = point + 1;
    c2 = mod(stream(point), 8) + 1;   point = point + 1;
    tmp = M(c1, 1:8); M(c1, 1:8) = M(c2, 1:8); M(c2, 1:8) = tmp;
    r1 = mod(stream(point), 8) + 1;   point = point + 1;
    r2 = mod(stream(point), 8) + 1;   point = point + 1;
    tmp = M(1:8, r1); M(1:8, r1) = M(1:8, r2); M(1:8, r2) = tmp;
end
sbox = reshape(M.', 1, 256);   % row-major flatten back
end
