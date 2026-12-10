function out = detectCycle(step, keyFun, state0, budget, dim)
% Generic full-state cycle detector over a deterministic finite-state map.
% step:   next = step(state)
% keyFun: char key = keyFun(state) over the FULL deterministic state
% Reports detected/transient/period/budget; when no repeat is found within
% the budget it reports detected=false rather than claiming "no cycle".
out = struct('detected', false, 'transient', NaN, 'period', NaN, ...
    'budget', budget, 'stateDimension', dim);
seen = containers.Map('KeyType', 'char', 'ValueType', 'double');
state = state0;
for i = 0:budget
    key = keyFun(state);
    if isKey(seen, key)
        out.detected = true;
        out.transient = seen(key);
        out.period = i - seen(key);
        return;
    end
    seen(key) = i;
    if i == budget
        return;
    end
    state = step(state);
end
end
