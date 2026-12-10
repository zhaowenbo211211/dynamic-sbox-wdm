function r = sacMatrix(sbox)
% Strict Avalanche Criterion dependence matrix. SAC(i,j) is the probability
% that flipping input bit j changes output bit i, evaluated exhaustively over
% all 2^n inputs (so values are multiples of 1/2^n). maxDeviation is the
% largest |SAC(i,j) - 0.5|, the standard "SAC deviation" summary.
[L, n] = validateSbox(sbox); %#ok<ASGLU>
bits = truthTables(sbox);
x = (0:L-1).';
M = zeros(n, n);
for j = 1:n
    xj = bitxor(x, 2^(j-1));
    flipped = bits(xj + 1, :);
    for i = 1:n
        M(i,j) = sum(bits(:,i) ~= flipped(:,i)) / L;
    end
end
r = struct('matrix', M, 'mean', mean(M(:)), ...
    'maxDeviation', max(abs(M(:) - 0.5)), 'min', min(M(:)), 'max', max(M(:)));
end
