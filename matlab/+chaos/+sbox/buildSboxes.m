function result = buildSboxes(stream, cfg)
% Construct S-boxes by consuming a pre-generated integer stream with an
% explicit cursor. The stream is generated once and reused across parameter
% candidates: the cursor resets to 1 at each new candidate, failed attempts
% continue consuming, and each attempt reuses a fresh copy of sInit.
%
% cfg.mode        'single-gen' (first = 1..255) | 'gen-list' (first x 128 gens)
% cfg.maxDef      DDT threshold (default 10)
% cfg.swapTimes   swap rounds per attempt (default 2)
% cfg.maxAttempts attempts per candidate (default 200)
% cfg.keep        save upper bound (default 1000); never pads with duplicates
%
% result.sboxList (1xN cell of 1x256), first/gen/attempts (1xN), diagnostics.
if nargin < 2 || isempty(cfg), cfg = struct(); end
if ~isfield(cfg,'mode') || isempty(cfg.mode), cfg.mode = 'single-gen'; end
cfg.mode = validatestring(cfg.mode, {'single-gen','gen-list'});
if ~isfield(cfg,'maxDef') || isempty(cfg.maxDef), cfg.maxDef = 10; end
if ~isfield(cfg,'swapTimes') || isempty(cfg.swapTimes), cfg.swapTimes = 2; end
if ~isfield(cfg,'maxAttempts') || isempty(cfg.maxAttempts), cfg.maxAttempts = 200; end
if ~isfield(cfg,'keep') || isempty(cfg.keep), cfg.keep = 1000; end
validateattributes(cfg.maxDef, {'double'}, {'scalar','integer','nonnegative','finite'});
validateattributes(cfg.swapTimes, {'double'}, {'scalar','integer','nonnegative','finite'});
validateattributes(cfg.maxAttempts, {'double'}, {'scalar','integer','positive','finite'});
validateattributes(cfg.keep, {'double'}, {'scalar','integer','positive','finite'});
validateattributes(stream, {'double'}, {'vector','integer','nonnegative','finite'});
stream = stream(:).';

required = (256 + cfg.swapTimes*4) * cfg.maxAttempts;
if numel(stream) < required
    error('chaos:sbox:StreamShort', ...
        'Stream too short: need %d words for maxAttempts=%d, have %d.', ...
        required, cfg.maxAttempts, numel(stream));
end

sboxList = {}; firstList = []; genList = []; attemptsList = [];
candidatesVisited = 0; totalAttempts = 0;
exhausted = false; stopReason = '';

if strcmp(cfg.mode, 'single-gen')
    totalCandidates = 255;
    for first = 1:255
        [sInit, gen] = chaos.sbox.sboxInit(first);
        point = 1;
        for attempt = 1:cfg.maxAttempts
            [sbox, point] = chaos.sbox.genSboxInit(stream, point, sInit);
            [sbox, point] = chaos.sbox.swapColumnRow(sbox, stream, point, cfg.swapTimes);
            totalAttempts = totalAttempts + 1;
            if chaos.sbox.checkSbox(sbox, cfg.maxDef)
                sboxList{end+1} = sbox; %#ok<AGROW>
                firstList(end+1) = first; %#ok<AGROW>
                genList(end+1) = gen; %#ok<AGROW>
                attemptsList(end+1) = attempt; %#ok<AGROW>
                break;
            end
        end
        candidatesVisited = candidatesVisited + 1;
        if numel(sboxList) >= cfg.keep
            stopReason = 'keep-reached';
            break;
        end
    end
else
    allGens = chaos.sbox.sboxGenList();
    totalCandidates = 255 * numel(allGens);
    for first = 1:255
        now = first;
        for gi = 1:numel(allGens)
            gen = allGens(gi);
            sInit = zeros(1, 256);
            for j = 1:256
                sInit(j) = now;
                now = mod(now + gen, 256);
            end
            point = 1;
            for attempt = 1:cfg.maxAttempts
                [sbox, point] = chaos.sbox.genSboxInit(stream, point, sInit);
                [sbox, point] = chaos.sbox.swapColumnRow(sbox, stream, point, cfg.swapTimes);
                totalAttempts = totalAttempts + 1;
                if chaos.sbox.checkSbox(sbox, cfg.maxDef)
                    sboxList{end+1} = sbox; %#ok<AGROW>
                    firstList(end+1) = first; %#ok<AGROW>
                    genList(end+1) = gen; %#ok<AGROW>
                    attemptsList(end+1) = attempt; %#ok<AGROW>
                    break;
                end
            end
            candidatesVisited = candidatesVisited + 1;
            if numel(sboxList) >= cfg.keep
                stopReason = 'keep-reached';
                break;
            end
        end
        if strcmp(stopReason, 'keep-reached')
            break;
        end
    end
end

if isempty(stopReason)
    exhausted = true;
    stopReason = 'exhausted';
end

result = struct();
result.sboxList = sboxList;
result.first = firstList;
result.gen = genList;
result.attempts = attemptsList;
result.diagnostics = struct( ...
    'mode', cfg.mode, 'maxDef', cfg.maxDef, 'swapTimes', cfg.swapTimes, ...
    'maxAttempts', cfg.maxAttempts, 'requestedKeep', cfg.keep, ...
    'kept', numel(sboxList), 'exhausted', exhausted, 'stopReason', stopReason, ...
    'totalCandidates', totalCandidates, 'candidatesVisited', candidatesVisited, ...
    'totalAttempts', totalAttempts);
end
