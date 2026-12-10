classdef HistoricalPrng < handle
    % Historical PRNG post-processing over a chaos.core.Sequence.
    % 'historical-8bit'  -> 12-bit words (accumulator + zero recovery).
    % 'historical-16bit' -> 10-bit words (head/tail bit mask on the x stream).
    % The variant fully determines Bits/Head/Tail; the constructor rejects
    % any other combination rather than reusing the same historical label.
    properties (Constant)
        Version = 'prng-v1';
    end
    properties (SetAccess = private)
        Variant
        Bits
        Head
        Tail
        SourceOffset
        Acc
        OutputCount
    end
    properties (Access = private)
        % Live source handle is not exposed: external code queries state only
        % through snapshot(), never by reaching the mutable Sequence object.
        Source
    end
    methods
        function obj = HistoricalPrng(source, variant, head, tail)
            [bits, headDef, tailDef] = chaos.prng.HistoricalPrng.variantInfo(variant);
            if nargin >= 3 && ~isempty(head) && ~isequal(head, headDef)
                error('chaos:prng:VariantMismatch', ...
                    'head %d does not match variant %s (head=%d).', head, variant, headDef);
            end
            if nargin >= 4 && ~isempty(tail) && ~isequal(tail, tailDef)
                error('chaos:prng:VariantMismatch', ...
                    'tail %d does not match variant %s (tail=%d).', tail, variant, tailDef);
            end
            if ~isa(source, 'chaos.core.Sequence')
                error('chaos:prng:Source', 'source must be a chaos.core.Sequence.');
            end
            snap = source.snapshot();
            if ~strcmp(snap.config.mode, 'historical-shift')
                error('chaos:prng:Mode', ...
                    'source mode must be ''historical-shift'' (got ''%s'').', snap.config.mode);
            end
            if snap.config.bits ~= bits
                error('chaos:prng:Bits', ...
                    'source bits %d does not match variant %s (bits=%d).', snap.config.bits, variant, bits);
            end
            obj.Variant = variant;
            obj.Bits = bits;
            obj.Head = headDef;
            obj.Tail = tailDef;
            % Private independent source: the caller may keep advancing the
            % original source, and two PRNGs never share one active source.
            obj.Source = chaos.core.Sequence.fromSnapshot(snap);
            obj.SourceOffset = snap.sampleCount;
            obj.OutputCount = 0;
            if strcmp(variant, 'historical-8bit')
                obj.Acc = [1 1 1];
            else
                obj.Acc = [];
            end
        end

        function words = next(obj, n)
            validateattributes(n, {'double'}, {'scalar','integer','nonnegative','finite'});
            words = zeros(n, 1);
            if n == 0
                return;
            end
            samples = obj.Source.next(n);
            if strcmp(obj.Variant, 'historical-8bit')
                modulus = 2^(3*obj.Bits - obj.Head) - 1;   % 2^12 - 1 = 4095
                for i = 1:n
                    wx = samples(i,1) * 2^obj.Bits;
                    wy = samples(i,2) * 2^obj.Bits;
                    wz = samples(i,3) * 2^obj.Bits;
                    tx = wx * obj.Acc(1)^3;
                    ty = wy * obj.Acc(2)^2;
                    tz = wz * obj.Acc(3);
                    s = tx + ty + tz;
                    ax = mod(tx, 256); ay = mod(ty, 256); az = mod(tz, 256);
                    if ax == 0, ax = 1102; end
                    if ay == 0, ay = 423; end
                    if az == 0, az = 7; end
                    obj.Acc = [ax ay az];
                    words(i) = mod(s, modulus) + 1;   % {1..4095}, never 0
                    if obj.Tail > 0
                        words(i) = bitshift(words(i), -obj.Tail);
                    end
                end
            else
                w = samples(:,1) * 2^obj.Bits;
                words = bitshift(bitand(w, 2^(obj.Bits - obj.Head) - 1), -obj.Tail);
            end
            obj.OutputCount = obj.OutputCount + n;
        end

        function s = snapshot(obj)
            s = struct('schema', obj.Version, 'variant', obj.Variant, ...
                'bits', obj.Bits, 'head', obj.Head, 'tail', obj.Tail, ...
                'source', obj.Source.snapshot(), 'sourceOffset', obj.SourceOffset, ...
                'acc', obj.Acc, 'outputCount', obj.OutputCount);
        end
    end
    methods (Static)
        function [bits, head, tail] = variantInfo(variant)
            if ~ischar(variant) || isempty(variant)
                error('chaos:prng:Variant', 'variant must be a non-empty char vector.');
            end
            switch variant
                case 'historical-8bit'
                    bits = 8; head = 12; tail = 0;
                case 'historical-16bit'
                    bits = 16; head = 4; tail = 2;
                otherwise
                    error('chaos:prng:Variant', 'Unknown variant "%s".', variant);
            end
        end

        function obj = fromSnapshot(s)
            if ~isstruct(s) || ~isfield(s,'schema') || ~strcmp(s.schema, chaos.prng.HistoricalPrng.Version)
                error('chaos:prng:Version', 'Unsupported PRNG checkpoint.');
            end
            [bits, headDef, tailDef] = chaos.prng.HistoricalPrng.variantInfo(s.variant);
            if ~isequal([s.bits s.head s.tail], [bits headDef tailDef])
                error('chaos:prng:VariantMismatch', 'Checkpoint params do not match variant %s.', s.variant);
            end
            if strcmp(s.variant, 'historical-8bit')
                validateattributes(s.acc, {'double'}, {'size',[1 3],'integer','nonnegative','finite'});
            elseif ~isempty(s.acc)
                error('chaos:prng:State', '16-bit checkpoint must have empty Acc.');
            end
            validateattributes(s.outputCount, {'double'}, {'scalar','integer','nonnegative','finite'});
            validateattributes(s.sourceOffset, {'double'}, {'scalar','integer','nonnegative','finite'});
            if s.source.sampleCount ~= s.sourceOffset + s.outputCount
                error('chaos:prng:State', 'Inconsistent source offset / output count.');
            end
            src = chaos.core.Sequence.fromSnapshot(s.source);
            obj = chaos.prng.HistoricalPrng(src, s.variant);
            obj.Acc = s.acc;
            obj.OutputCount = s.outputCount;
            obj.SourceOffset = s.sourceOffset;
        end
    end
end
