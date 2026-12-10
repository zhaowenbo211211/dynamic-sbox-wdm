function r = coordinateNonlinearity(sbox)
% Coordinate nonlinearity of each output bit of an n-bit S-box permutation.
% For output bit i (i = 0..n-1): NL_i = 2^(n-1) - 0.5 * max_w |W_i(w)| where
% W_i is the Walsh-Hadamard spectrum of the Boolean function x -> bit_i(S(x)).
% Range [0, 2^(n-1)]; for n=8 the maximum is 112, reached by the AES S-box.
[L, n] = validateSbox(sbox); %#ok<ASGLU>
bits = truthTables(sbox);
nl = zeros(1, n);
for i = 1:n
    g = 1 - 2*double(bits(:, i));          % (-1)^{bit_i}
    W = fht(g);
    nl(i) = 2^(n-1) - 0.5*max(abs(W));
end
r = struct('values', nl, 'min', min(nl), 'max', max(nl), 'mean', mean(nl));
end
