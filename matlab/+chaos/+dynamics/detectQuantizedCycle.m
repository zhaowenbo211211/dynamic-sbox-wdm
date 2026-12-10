function out = detectQuantizedCycle(r, initial, burnIn, bits, budget)
% Full-state (x,y,z,zDelay) cycle detection for the quantized core map,
% which has no auxiliary shift state. The key covers all four state
% components; observing only x repeat is not treated as a full cycle.
q = chaos.core.FloorQuantizer(bits);
m = chaos.core.HistoricalApplicationMap(q.apply(r));
state = q.apply([initial 0]);
for k = 1:burnIn
    state = q.apply(m.step(state));
end
step = @(s) q.apply(m.step(s));
key = @(s) sprintf('%d,', round(s * 2^bits));
out = chaos.dynamics.detectCycle(step, key, state, budget, 4);
end
