function r = bicNonlinearity(sbox)
% Bit Independence Criterion (nonlinearity): N(f_i xor f_j) for each output
% bit pair i < j. The matrix is symmetric with a zero diagonal; the reported
% min/mean are over the off-diagonal entries only.
[L, n] = validateSbox(sbox); %#ok<ASGLU>
bits = truthTables(sbox);
M = zeros(n, n);
for i = 1:n
    for j = i+1:n
        g = 1 - 2*double(mod(bits(:,i) + bits(:,j), 2));
        W = fht(g);
        nl = 2^(n-1) - 0.5*max(abs(W));
        M(i,j) = nl;
        M(j,i) = nl;
    end
end
off = M(triu(true(n), 1));
r = struct('matrix', M, 'min', min(off), 'mean', mean(off));
end
