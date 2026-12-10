classdef Sequence < handle
    % Stateful sample source. next(N) returns N-by-3, record BEFORE advancement.
    % Modes: quantized-map (no mixer/recovery), historical-shift (legacy policy).
    properties (Constant)
        Version = 'sequence-v1';
    end
    properties (SetAccess = private)
        Config
        State
        SampleCount = 0
        TransitionCount = 0
    end
    properties (Access = private)
        Map
        Quantizer
        StepGenerator
        RecoveryOrigin
    end
    methods
        function obj = Sequence(config)
            required={'bits','r','initial','burnIn','mode'};
            if ~isstruct(config) || ~isscalar(config) || ~all(isfield(config,required)) ...
                    || numel(fieldnames(config))~=numel(required)
                error('chaos:Config','Config must contain exactly bits,r,initial,burnIn,mode.');
            end
            validateattributes(config.initial,{'double'},{'size',[1 3],'finite','real','>=',0,'<',1});
            validateattributes(config.burnIn,{'double'},{'scalar','integer','nonnegative','finite'});
            validateattributes(config.r,{'double'},{'scalar','finite','real'});
            config.mode=validatestring(config.mode,{'quantized-map','historical-shift'});
            obj.Quantizer=chaos.core.FloorQuantizer(config.bits);
            if strcmp(config.mode,'historical-shift')
                obj.StepGenerator=chaos.core.LegacyStepGenerator(config.bits);
            end
            obj.Config=config;
            obj.Map=chaos.core.HistoricalApplicationMap(obj.Quantizer.apply(config.r));
            obj.State=obj.Quantizer.apply([config.initial 0]);
            obj.RecoveryOrigin=config.initial;
            for i=1:config.burnIn, obj.advance(); end
        end
        function samples = next(obj,n)
            validateattributes(n,{'double'},{'scalar','integer','nonnegative','finite'});
            samples=zeros(n,3);
            for i=1:n
                if strcmp(obj.Config.mode,'historical-shift') && all(obj.State(1:3)==0)
                    for j=1:3
                        [obj.StepGenerator,k]=obj.StepGenerator.next();
                        obj.RecoveryOrigin(j)=mod(k/(3*obj.Config.bits)+obj.RecoveryOrigin(j),1);
                    end
                    obj.State(1:3)=obj.Quantizer.apply(obj.RecoveryOrigin);
                end
                samples(i,:)=obj.State(1:3);
                obj.advance();
                obj.SampleCount=obj.SampleCount+1;
            end
        end
        function s = snapshot(obj)
            sg=[];
            if ~isempty(obj.StepGenerator), sg=obj.StepGenerator.snapshot(); end
            s=struct('schema',obj.Version,'mapVersion',obj.Map.Version, ...
                'config',obj.Config,'state',obj.State,'sampleCount',obj.SampleCount, ...
                'transitionCount',obj.TransitionCount,'recoveryOrigin',obj.RecoveryOrigin, ...
                'stepGenerator',sg);
        end
        function saveCheckpoint(obj,path)
            checkpoint=obj.snapshot(); %#ok<NASGU>
            % A new checkpoint file is required; historical results cannot be overwritten.
            if isfile(path), error('chaos:CheckpointExists','Checkpoint already exists.'); end
            save(path,'checkpoint','-v7');
        end
    end
    methods (Access = private)
        function advance(obj)
            out=obj.Map.step(obj.State);
            if strcmp(obj.Config.mode,'historical-shift')
                [obj.StepGenerator,k]=obj.StepGenerator.next();
                out(1:3)=chaos.core.LegacyBitMixer.apply(out(1:3),obj.Config.bits,k);
            end
            obj.State=obj.Quantizer.apply(out);
            obj.TransitionCount=obj.TransitionCount+1;
        end
    end
    methods (Static)
        function obj = loadCheckpoint(path)
            data=load(path,'checkpoint');
            obj=chaos.core.Sequence.fromSnapshot(data.checkpoint);
        end
        function obj = fromSnapshot(s)
            if ~isstruct(s) || ~isfield(s,'schema') || ~strcmp(s.schema,chaos.core.Sequence.Version) ...
                    || ~isfield(s,'mapVersion') || ~strcmp(s.mapVersion,chaos.core.HistoricalApplicationMap.Version)
                error('chaos:CheckpointVersion','Unsupported core/map checkpoint version.');
            end
            config=s.config; config.burnIn=0;
            obj=chaos.core.Sequence(config);
            validateattributes(s.state,{'double'},{'size',[1 4],'real','finite','>=',0,'<',1});
            validateattributes(s.recoveryOrigin,{'double'},{'size',[1 3],'real','finite','>=',0,'<',1});
            validateattributes(s.sampleCount,{'double'},{'scalar','integer','nonnegative','finite'});
            validateattributes(s.transitionCount,{'double'},{'scalar','integer','nonnegative','finite'});
            validateattributes(s.config.burnIn,{'double'},{'scalar','integer','nonnegative','finite'});
            if ~isequal(s.state,obj.Quantizer.apply(s.state)) ...
                    || s.transitionCount~=s.sampleCount+s.config.burnIn
                error('chaos:CheckpointState','Invalid lattice or transition count.');
            end
            if strcmp(config.mode,'historical-shift')
                obj.StepGenerator=chaos.core.LegacyStepGenerator.fromSnapshot(s.stepGenerator);
                if obj.StepGenerator.Bits~=config.bits
                    error('chaos:CheckpointState','Shift precision differs from config.');
                end
            elseif ~isempty(s.stepGenerator)
                error('chaos:CheckpointState','Unexpected step-generator state.');
            end
            obj.Config=s.config; obj.State=s.state;
            obj.SampleCount=s.sampleCount; obj.TransitionCount=s.transitionCount;
            obj.RecoveryOrigin=s.recoveryOrigin;
        end
    end
end
