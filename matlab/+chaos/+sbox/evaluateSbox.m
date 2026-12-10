function r = evaluateSbox(sbox)
% Aggregate all independent S-box metrics into a single struct. Each
% sub-metric is also available as its own stateless package function.
r = struct();
r.differentialUniformity = chaos.sbox.diffTableMax(sbox);
r.coordinateNonlinearity = chaos.sbox.coordinateNonlinearity(sbox);
r.vectorNonlinearity = chaos.sbox.vectorNonlinearity(sbox);
r.bicNonlinearity = chaos.sbox.bicNonlinearity(sbox);
r.sacMatrix = chaos.sbox.sacMatrix(sbox);
r.bicSacMatrix = chaos.sbox.bicSacMatrix(sbox);
r.boomerangUniformity = chaos.sbox.boomerangUniformity(sbox);
r.autocorrelation = chaos.sbox.autocorrelation(sbox);
end
