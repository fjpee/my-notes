
--- Log a message to the console using the debug log level.
declare function debug(message: any): ()
-- Log a message to the console using the default log level. Prefer print() instead.
declare function log(message: any): ()
--- Log a message to the console using the default log level.
declare function print(message: any): ()
--- Log a message to the console using the warning log level.
declare function warn(message: any): ()
--- Log a message to the console using the error log level. Unlike `error()` This won't raise an error.
declare function issue(message: any): ()

type Delegate<T...> = {
	listen: (fn: (T...) -> ()) -> ()
}

declare extern type Enum with
	function GetEnumItems(self): { any }
end

declare extern type EnumItem with
	Name: string
	Value: number
	EnumType: Enum
	function IsA(self, enumName: string): boolean
end

declare extern type A2PreventQuestCheatingGrabResponse extends EnumItem with end
declare extern type EnumA2PreventQuestCheatingGrabResponse_INTERNAL extends Enum with
	PreventGrabbingOtherPlayers: A2PreventQuestCheatingGrabResponse
	AllowGrabbingOtherPlayers: A2PreventQuestCheatingGrabResponse
	EA2PreventQuestCheatingGrabResponse_MAX: A2PreventQuestCheatingGrabResponse
end

declare extern type A2PreventQuestCheatingThrusterResponse extends EnumItem with end
declare extern type EnumA2PreventQuestCheatingThrusterResponse_INTERNAL extends Enum with
	PreventThrustersAndFailAfterDuration: A2PreventQuestCheatingThrusterResponse
	AllowThrusters: A2PreventQuestCheatingThrusterResponse
	EA2PreventQuestCheatingThrusterResponse_MAX: A2PreventQuestCheatingThrusterResponse
end

declare extern type Axis extends EnumItem with end
declare extern type EnumAxis_INTERNAL extends Enum with
	None: Axis
	X: Axis
	Y: Axis
	Z: Axis
	EAxis_MAX: Axis
end

declare extern type GrabbableHandFollow extends EnumItem with end
declare extern type EnumGrabbableHandFollow_INTERNAL extends Enum with
	Pull: GrabbableHandFollow
	EGrabbableHandFollow_MAX: GrabbableHandFollow
end

declare extern type TextJustify extends EnumItem with end
declare extern type EnumTextJustify_INTERNAL extends Enum with
	Left: TextJustify
	Center: TextJustify
	Right: TextJustify
	InvariantLeft: TextJustify
	InvariantRight: TextJustify
	ETextJustify_MAX: TextJustify
end

declare extern type SpectatorEmote extends EnumItem with end
declare extern type EnumSpectatorEmote_INTERNAL extends Enum with
	None: SpectatorEmote
	Affirmative: SpectatorEmote
	Negative: SpectatorEmote
	Left: SpectatorEmote
	Right: SpectatorEmote
	Up: SpectatorEmote
	Down: SpectatorEmote
	Wave: SpectatorEmote
	XX: SpectatorEmote
	Wink: SpectatorEmote
	Suspicious: SpectatorEmote
	ESpectatorEmote_MAX: SpectatorEmote
end

declare extern type SlateVisibility extends EnumItem with end
declare extern type EnumSlateVisibility_INTERNAL extends Enum with
	Visible: SlateVisibility
	Collapsed: SlateVisibility
	hidden: SlateVisibility
	HitTestInvisible: SlateVisibility
	SelfHitTestInvisible: SlateVisibility
	ESlateVisibility_MAX: SlateVisibility
end

declare extern type AxDLCType extends EnumItem with end
declare extern type EnumAxDLCType_INTERNAL extends Enum with
	File: AxDLCType
	Chunk: AxDLCType
	Mod: AxDLCType
	EAxDLCType_MAX: AxDLCType
end

declare extern type GrabbableConstrainedMovement extends EnumItem with end
declare extern type EnumGrabbableConstrainedMovement_INTERNAL extends Enum with
	Free: GrabbableConstrainedMovement
	TranslateOneAxis: GrabbableConstrainedMovement
	TranslateTwoAxis: GrabbableConstrainedMovement
	RotateOneAxis: GrabbableConstrainedMovement
	RotateTwoAxis: GrabbableConstrainedMovement
	RotateFree: GrabbableConstrainedMovement
	RotateCone: GrabbableConstrainedMovement
	Custom: GrabbableConstrainedMovement
	EGrabbableConstrainedMovement_MAX: GrabbableConstrainedMovement
end

declare extern type N_PropState extends EnumItem with end
declare extern type EnumN_PropState_INTERNAL extends Enum with
	NewEnumerator0: N_PropState
	NewEnumerator4: N_PropState
	NewEnumerator2: N_PropState
	NewEnumerator3: N_PropState
	NewEnumerator1: N_PropState
	NewEnumerator5: N_PropState
	EN_MAX: N_PropState
end

type ENUM_LIST = {
	A2PreventQuestCheatingGrabResponse: EnumA2PreventQuestCheatingGrabResponse_INTERNAL,
	A2PreventQuestCheatingThrusterResponse: EnumA2PreventQuestCheatingThrusterResponse_INTERNAL,
	Axis: EnumAxis_INTERNAL,
	GrabbableHandFollow: EnumGrabbableHandFollow_INTERNAL,
	TextJustify: EnumTextJustify_INTERNAL,
	SpectatorEmote: EnumSpectatorEmote_INTERNAL,
	SlateVisibility: EnumSlateVisibility_INTERNAL,
	AxDLCType: EnumAxDLCType_INTERNAL,
	GrabbableConstrainedMovement: EnumGrabbableConstrainedMovement_INTERNAL,
	N_PropState: EnumN_PropState_INTERNAL,
} & { GetEnumItems: (self: ENUM_LIST) -> { Enum } }
declare Enum: ENUM_LIST


export type Ref = any
export type Callable = (...any) -> ()
export type float = number
export type double = number
export type int = number
export type uint8 = number
export type uint16 = number
export type uint32 = number
export type int8 = number
export type int16 = number
export type int32 = number
export type UInt8Value = uint8
export type bool = boolean
--- A simple Vector type which holds 3 Numbers, X+ is Forward, Y+ is Right, Z+ is Up
declare extern type Vector with
	--- The X Component of the Vector, Positive is Forward
	x: float
	--- The Y Component of the Vector, Positive is Right
	y: float
	--- The Z Component of the Vector, Positive is Up
	z: float
	function __tostring (self): String
	function __mul (self, rhs: float): Vector
	function __add (self, rhs: Vector): Vector
	function __sub (self, rhs: Vector): Vector
	function __div (self, rhs: float): Vector
	function __unm (self): Vector
	function __len (self): float
	function __eq (self, rhs: Vector): bool
	function __render (self): String
	--- Projects self onto a
	function projectOnTo (self, a: Vector): Vector
	--- Gets the magnitude of the vector
	function length (self): float
	--- Gets the squared magnitude of the vector
	function squaredLength (self): float
	--- Creates a unit vector of length 1
	function normalize (self): Vector
	--- Creates a unit vector of length 1. Returns zero vector by default if vector length is too small to safely normalize.
	function getSafeNormal (self): Vector
	--- Checks whether the vector is normalized
	function isNormalized (self): bool
	--- Get the maximum value of the vector's components
	function getMax (self): float
	--- Get the minimum value of the vector's components
	function getMin (self): float
	--- Get the maximum absolute value of the vector's components
	function getAbsMax (self): float
	--- Get the minimum absolute value of the vector's components
	function getAbsMin (self): float
	--- Get a copy of this vector with absolute value of each component
	function getAbs (self): Vector
	--- Checks whether a vector is near to zero within a reasonable tolerance
	function isNearlyZero (self): bool
	--- Checks whether all components of a vector are exactly zero
	function isZero (self): bool
	--- Get a copy of the vector as sign only. Each component ise set to +1 or -1, with the sign of zero treated as +1
	function getSignVector (self): Vector
	--- Rotates self by degrees around axis. Assumes axis is normalized
	function rotateAngleAxis (self, degrees: float, axis: Vector): Vector
	--- Rotates self by radians around axis. Assumes axis is normalized
	function rotateAngleAxisRad (self, radians: float, axis: Vector): Vector
	--- Utility to check if there are any non-finite values (NaN or Inf) in this vector
	function containsNan (self): bool
	--- Calculate the dot product of two vectors
	function dot (self, rhs: Vector): float
	--- Calculate the cross product of two vectors
	function cross (self, rhs: Vector): Vector
	--- Calculate the distance between two vectors
	function distance (self, rhs: Vector): float
	--- Interpolates between two points start and end with 0 <= t <= 1
	function lerp (self, _end: Vector, t: float): Vector
end

declare extern type Vector_Class with
	--- Zero vector (0,0,0)
	zeroVector: Vector
	--- One vector (1,1,1)
	oneVector: Vector
	--- Up vector (0,0,1)
	upVector: Vector
	--- down vector (0,0,-1)
	downVector: Vector
	--- Left vector (0,-1,0)
	leftVector: Vector
	--- Right vector (0,1,0)
	rightVector: Vector
	--- Forward vector (1,0,0)
	forwardVector: Vector
	--- Backward vector (-1,0,0)
	backwardVector: Vector
	--- Construct a new Vector using 3 numbers
	new: (X: float, Y: float, Z: float) -> Vector
	--- Calculate the dot product of two vectors
	dot: (lhs: Vector, rhs: Vector) -> float
	--- Calculate the cross product of two vectors
	cross: (lhs: Vector, rhs: Vector) -> Vector
	--- Calculate the distance between two vectors
	distance: (lhs: Vector, rhs: Vector) -> float
	--- Interpolates between two points start and end with 0 <= t <= 1
	lerp: (start: Vector, _end: Vector, t: float) -> Vector
end
declare Vector: Vector_Class

export type Vec3 = Vector
--- A simple Vector type which holds 3 Numbers, X+ is Forward, Y+ is Right, Z+ is Up
declare extern type Vector2 with
	--- The X Component of the Vector, Positive is Forward
	x: float
	--- The Y Component of the Vector, Positive is Right
	y: float
	function __tostring (self): String
	function __mul (self, rhs: float): Vector2
	function __add (self, rhs: Vector2): Vector2
	function __sub (self, rhs: Vector2): Vector2
	function __div (self, rhs: float): Vector2
	function __unm (self): Vector2
	function __len (self): float
	function __eq (self, rhs: Vector2): bool
	function __render (self): String
	--- Gets the magnitude of the vector
	function length (self): float
	--- Gets the squared magnitude of the vector
	function squaredLength (self): float
	--- Creates a unit vector of length 1
	function normalize (self): Vector2
	--- Creates a unit vector of length 1. Returns zero vector by default if vector length is too small to safely normalize.
	function getSafeNormal (self): Vector2
	--- Checks whether the vector is normalized
	function isNormalized (self): bool
	--- Get the maximum value of the vector's components
	function getMax (self): float
	--- Get the minimum value of the vector's components
	function getMin (self): float
	--- Get the maximum absolute value of the vector's components
	function getAbsMax (self): float
	--- Get the minimum absolute value of the vector's components
	function getAbsMin (self): float
	--- Get a copy of this vector with absolute value of each component
	function getAbs (self): Vector2
	--- Checks whether a vector is near to zero within a reasonable tolerance
	function isNearlyZero (self): bool
	--- Checks whether all components of a vector are exactly zero
	function isZero (self): bool
	--- Get a copy of the vector as sign only. Each component ise set to +1 or -1, with the sign of zero treated as +1
	function getSignVector (self): Vector2
	--- Utility to check if there are any non-finite values (NaN or Inf) in this vector
	function containsNan (self): bool
	--- Calculate the dot product of two vectors
	function dot (self, rhs: Vector2): float
	--- Calculate the distance between two vectors
	function distance (self, rhs: Vector2): float
	--- Interpolates between two points start and end with 0 <= t <= 1
	function lerp (self, _end: Vector2, t: float): Vector2
end

declare extern type Vector2_Class with
	--- Zero vector (0,0)
	zeroVector: Vector2
	--- One vector (1,1)
	oneVector: Vector2
	--- Normalized one vector (sqrt(2),sqrt(2))
	unitDiagonal: Vector2
	--- Unit Y vector (0,1)
	unitY: Vector2
	--- Unit X vector (0,1)
	unitX: Vector2
	--- Construct a new Vector2 using 2 numbers
	new: (X: float, Y: float) -> Vector2
	--- Calculate the dot product of two vectors
	dot: (lhs: Vector2, rhs: Vector2) -> float
	--- Calculate the distance between two vectors
	distance: (lhs: Vector2, rhs: Vector2) -> float
	--- Interpolates between two points start and end with 0 <= t <= 1
	lerp: (start: Vector2, _end: Vector2, t: float) -> Vector2
end
declare Vector2: Vector2_Class

export type Vec2 = Vector2
export type Vector2D = Vector2
--- A simple Quaternion type which holds 4 Numbers
declare extern type Quat with
	--- The X Component of the Quaternion
	x: float
	--- The Y Component of the Quaternion
	y: float
	--- The Z Component of the Quaternion
	z: float
	--- The W Component of the Quaternion
	w: float
	function __tostring (self): String
	__mul:
		((self: Quat, Rhs: Quat) -> Quat)
		& ((self: Quat, Rhs: float) -> Quat)
		& ((Lhs: float, self: Quat) -> Quat)
	function __add (self, Rhs: Quat): Quat
	function __sub (self, Rhs: Quat): Quat
	function __div (self, Rhs: float): Quat
	function __unm (self): Quat
	function __eq (self, Rhs: Quat): bool
	--- Convert a Quaternion into floating-point Euler angles (in degrees)
	function euler (self): Vector
	--- Get the forward direction (X axis) after it has been rotated by this Quaternion
	function getForwardVector (self): Vector
	--- Get the right direction (Y axis) after it has been rotated by this Quaternion
	function getRightVector (self): Vector
	--- Get the up direction (Z axis) after it has been rotated by this Quaternion
	function getUpVector (self): Vector
	--- Rotate a vector by this quaternion
	function rotateVector (self, vector: Vector): Vector
	--- The inverse rotation of this quaternion
	function inverse (self): Quat
	--- Normalize this quaternion if it is large enough. If it is too small, returns an identity quaternion.
	function normalize (self): Quat
end

declare extern type Quat_Class with
	--- The identity quaternion, one with no rotation (0,0,0,1)
	identity: Quat
	--- Create a new Quaternion
	new: (X: float, Y: float, Z: float, W: float) -> Quat
	--- Convert (roll, pitch, yaw) Euler angles (in degrees) into a Quaternion.
	fromEuler: (Roll: float, Pitch: float, Yaw: float) -> Quat
	--- Return the Quaternion orientation corresponding to the direction in which the vector points.
	fromDirection: (FromDirection: Vector) -> Quat
	--- Create a quaternion from forward and up vectors
	fromXZ: (Forward: Vector, Up: Vector) -> Quat
	--- Finds the smallest rotation between two vectors
	findBetweenVectors: (Start: Vector, _end: Vector) -> Quat
	--- Spherical linear interpolation between a and b by 0 <= t <= 1
	slerp: (From: Quat, To: Quat, T: float) -> Quat
end
declare Quat: Quat_Class

--- A simple Rotator type which holds 3 Numbers, X+ is Pitch, Y+ is Yaw, Z+ is Roll
declare extern type Rotator with
	--- The X Component of the Rotator, Positive is Forward
	pitch: float
	--- The Y Component of the Rotator, Positive is Right
	yaw: float
	--- The Z Component of the Rotator, Positive is Up
	Roll: float
	function __tostring (self): String
	function __mul (self, rhs: float): Rotator
	function __add (self, rhs: Rotator): Rotator
	function __sub (self, rhs: Rotator): Rotator
	function __unm (self): nil
	function __eq (self): nil
	function __render (self): String
	--- Utility to check if there are any non-finite values (NaN or Inf) in this vector
	function containsNan (self): bool
	--- Interpolates between two points start and end with 0 <= t <= 1
	function lerp (self, _end: Rotator, t: float): Rotator
end

declare extern type Rotator_Class with
	--- Zero vector (0,0,0)
	zeroRotator: Rotator
	--- Construct a new Rotator using 3 numbers
	new: (X: float, Y: float, Z: float) -> Rotator
	--- Interpolates between two points start and end with 0 <= t <= 1
	lerp: (start: Rotator, _end: Rotator, t: float) -> Rotator
end
declare Rotator: Rotator_Class

--- A simple Transform type which holds 3 Numbers, X+ is Forward, Y+ is Right, Z+ is Up
declare extern type Transform with
	--- The position of the transform
	position: Vector
	--- The rotation of the transform
	rotation: Quat
	--- The scale of the transform
	scale: Vector
	function __tostring (self): String
	function __eq (self, rhs: Transform): bool
end

declare extern type Transform_Class with
	--- Identity transform
	identity: Transform
	--- Construct a new Transform using position, rotation, and/or scale
	new:
		((position: Vector, rotation: Quat, scale: Vector) -> Transform)
		& ((position: Vector, rotation: Quat) -> Transform)
		& ((position: Vector) -> Transform)
		& ((rotation: Quat) -> Transform)
end
declare Transform: Transform_Class

--- A simple DateTime type which holds 3 Numbers, X+ is Forward, Y+ is Right, Z+ is Up
declare extern type DateTime with
	--- The number of ticks (100 ns) since January 1 0001
	ticks: float
	function __tostring (self): String
	function __eq (self, rhs: DateTime): bool
end

declare extern type DateTime_Class with
	--- Get the current time
	getCurrentTime: () -> DateTime
	--- Construct a new DateTime from a given amount of ticks
	new: (ticks: float) -> DateTime
end
declare DateTime: DateTime_Class

--- A simple Color type which holds 4 Numbers
declare extern type Color with
	--- The X Component of the Color
	R: float
	--- The Y Component of the Color
	G: float
	--- The Z Component of the Color
	B: float
	--- The W Component of the Color
	W: float
	function __tostring (self): String
	function __eq (self, Rhs: Color): bool
end

declare extern type Color_Class with
	--- Gets the White Color
	White: Color
	--- Gets the Black Color
	Black: Color
	--- Gets the Transparent Color
	Transparent: Color
	--- Gets the Red Color
	Red: Color
	--- Gets the Green Color
	Green: Color
	--- Gets the Blue Color
	Blue: Color
	--- Gets the Yellow Color
	Yellow: Color
	--- Gets the Cyan Color
	Cyan: Color
	--- Gets the Magenta Color
	Magenta: Color
	--- Gets the Orange Color
	Orange: Color
	--- Gets the Purple Color
	Purple: Color
	--- Gets the Turquoise Color
	Turquoise: Color
	--- Gets the Silver Color
	Silver: Color
	--- Gets the Emerald Color
	Emerald: Color
	--- Create a new Color
	new: (R: float, G: float, B: float, A: float) -> Color
end
declare Color: Color_Class

--- A simple LinearColor type which holds 4 Numbers
declare extern type LinearColor with
	--- The X Component of the LinearColor
	R: float
	--- The Y Component of the LinearColor
	G: float
	--- The Z Component of the LinearColor
	B: float
	--- The W Component of the LinearColor
	W: float
	--- The alpha (W) Component of the LinearColor
	A: float
	function __tostring (self): String
	function __mul (self, Rhs: LinearColor): LinearColor
	function __eq (self, Rhs: LinearColor): bool
end

declare extern type LinearColor_Class with
	--- The X Component of the LinearColor
	White: LinearColor
	--- Create a new LinearColor
	new: (R: float, G: float, B: float, A: float) -> LinearColor
end
declare LinearColor: LinearColor_Class

--- A simple Guid type which holds 4 Numbers
declare extern type Guid with
	function __tostring (self): String
	function __eq (self, Rhs: Guid): bool
end

declare extern type Guid_Class with
end
declare Guid: Guid_Class

--- A simple CollisionResponseContainer type which holds 4 Numbers
declare extern type CollisionResponseContainer with
	function __tostring (self): String
	function __eq (self, Rhs: CollisionResponseContainer): bool
end

declare extern type CollisionResponseContainer_Class with
end
declare CollisionResponseContainer: CollisionResponseContainer_Class

export type String = string
export type Text = string
export type Name = string
--- Analog to FSoftObjectPath
declare extern type SoftObjectPath with
	function __tostring (self): String
	--- Resolve the object if it is already loaded.
	function resolveObject (self): SoftObjectPath
end

declare extern type SoftObjectPath_Class with
end
declare SoftObjectPath: SoftObjectPath_Class

--- Analog to FSoftClassPath
declare extern type SoftClassPath with
	function __tostring (self): String
	--- Resolve the object if it is already loaded.
	function resolveObject (self): SoftClassPath
end

declare extern type SoftClassPath_Class with
end
declare SoftClassPath: SoftClassPath_Class

--- Actor is the base class for an Object that can be placed or spawned in a level.
--- Actors may contain a collection of ActorComponents, which can be used to control how actors move, how they are rendered, etc.
--- The other main function of an Actor is the replication of properties and function calls across the network during play.
--- Actor initialization has multiple steps, here's the order of important virtual functions that get called:
--- - UObject::PostLoad: For actors statically placed in a level, the normal UObject PostLoad gets called both in the editor and during gameplay.
---                      This is not called for newly spawned actors.
--- - UActorComponent::OnComponentCreated: When an actor is spawned in the editor or during gameplay, this gets called for any native components.
---                                        For blueprint-created components, this gets called during construction for that component.
---                                        This is not called for components loaded from a level.
--- - AActor::PreRegisterAllComponents: For statically placed actors and spawned actors that have native root components, this gets called now.
---                                     For blueprint actors without a native root component, these registration functions get called later during construction.
--- - UActorComponent::RegisterComponent: All components are registered in editor and at runtime, this creates their physical/visual representation.
---                                       These calls may be distributed over multiple frames, but are always after PreRegisterAllComponents.
---                                       This may also get called later on after an UnregisterComponent call removes it from the world.
--- - AActor::PostRegisterAllComponents: Called for all actors both in the editor and in gameplay, this is the last function that is called in all cases.
--- - AActor::PostActorCreated: When an actor is created in the editor or during gameplay, this gets called right before construction.
---                             This is not called for components loaded from a level.
--- - AActor::UserConstructionScript: Called for blueprints that implement a construction script.
--- - AActor::OnConstruction: Called at the end of ExecuteConstruction, which calls the blueprint construction script.
---                           This is called after all blueprint-created components are fully created and registered.
---                           This is only called during gameplay for spawned actors, and may get rerun in the editor when changing blueprints.
--- - AActor::PreInitializeComponents: Called before InitializeComponent is called on the actor's components.
---                                    This is only called during gameplay and in certain editor preview windows.
--- - UActorComponent::Activate: This will be called only if the component has bAutoActivate set.
---                              It will also got called later on if a component is manually activated.
--- - UActorComponent::InitializeComponent: This will be called only if the component has bWantsInitializeComponentSet.
---                                         This only happens once per gameplay session.
--- - AActor::PostInitializeComponents: Called after the actor's components have been initialized, only during gameplay and some editor previews.
--- - AActor::BeginPlay: Called when the level starts ticking, only during actual gameplay.
---                      This normally happens right after PostInitializeComponents but can be delayed for networked or child actors.
declare extern type Actor with
	cast:
		((self: Actor, Type: PlayerController_Class) -> PlayerController)
		& ((self: Actor, Type: Mesh_Class) -> Mesh)
		& ((self: Actor, Type: MultiMesh_Class) -> MultiMesh)
		& ((self: Actor, Type: ModuleSlot_Class) -> ModuleSlot)
		& ((self: Actor, Type: TicketManager_Class) -> TicketManager)
		& ((self: Actor, Type: AnalogButton_Class) -> AnalogButton)
		& ((self: Actor, Type: A2CrankActor_Class) -> A2CrankActor)
		& ((self: Actor, Type: A2GatlingBallGun_Class) -> A2GatlingBallGun)
		& ((self: Actor, Type: A2GhostShipManagerActor_Class) -> A2GhostShipManagerActor)
		& ((self: Actor, Type: A2PresenceZone_Class) -> A2PresenceZone)
		& ((self: Actor, Type: PushButton_Class) -> PushButton)
		& ((self: Actor, Type: ProgressionCourse_Class) -> ProgressionCourse)
		& ((self: Actor, Type: A2RemoteControlBallTransmitter_Class) -> A2RemoteControlBallTransmitter)
		& ((self: Actor, Type: A2SoundPlayer_Class) -> A2SoundPlayer)
		& ((self: Actor, Type: DiscEntity_Class) -> DiscEntity)
		& ((self: Actor, Type: Course_Class) -> Course)
		& ((self: Actor, Type: GolfTee_Class) -> GolfTee)
		& ((self: Actor, Type: LuauMesh_Class) -> LuauMesh)
		& ((self: Actor, Type: LuauPointLight_Class) -> LuauPointLight)
		& ((self: Actor, Type: ScraprunActor_Class) -> ScraprunActor)
		& ((self: Actor, Type: ScraprunStatsTracker_Class) -> ScraprunStatsTracker)
		& ((self: Actor, Type: ScraprunTrapDescriptor_Class) -> ScraprunTrapDescriptor)
		& ((self: Actor, Type: ScraprunTrapInterface_Class) -> ScraprunTrapInterface)
		& ((self: Actor, Type: TextActor_Class) -> TextActor)
		& ((self: Actor, Type: VRPawn_Class) -> VRPawn)
		& ((self: Actor, Type: GameStateManagerBlueprintComponent_Class) -> GameStateManagerBlueprintComponent)
		& ((self: Actor, Type: GravityVolumeMovableComponent_Class) -> GravityVolumeMovableComponent)
		& ((self: Actor, Type: GravityVolumeComponent_Class) -> GravityVolumeComponent)
		& ((self: Actor, Type: LE_BP_ZDriftGamemode_C_Class) -> LE_BP_ZDriftGamemode_C)
		& ((self: Actor, Type: TeleporterComponent_Class) -> TeleporterComponent)
		& ((self: Actor, Type: BP_Scraprun_Scoreboard_Global_Class) -> BP_Scraprun_Scoreboard_Global)
		& ((self: Actor, Type: BP_Scraprun_MatchTypeBoard_Class) -> BP_Scraprun_MatchTypeBoard)
		& ((self: Actor, Type: BP_Scraprun_Catcher_Class) -> BP_Scraprun_Catcher)
		& ((self: Actor, Type: BP_ScraprunScoreboard_Class) -> BP_ScraprunScoreboard)
		& ((self: Actor, Type: BP_ScraprunQuests_Class) -> BP_ScraprunQuests)
		& ((self: Actor, Type: BP_ScraprunFXManager_Class) -> BP_ScraprunFXManager)
		& ((self: Actor, Type: BP_ImpulseGrenadeBucket_C_Class) -> BP_ImpulseGrenadeBucket_C)
		& ((self: Actor, Type: heartballdoor_Class) -> heartballdoor)
		& ((self: Actor, Type: BP_GHS_Timer_C_Class) -> BP_GHS_Timer_C)
		& ((self: Actor, Type: BP_AirlockDoor_Checkpoint_Class) -> BP_AirlockDoor_Checkpoint)
		& ((self: Actor, Type: DriftballControlPanelBlueprintComponent_Class) -> DriftballControlPanelBlueprintComponent)
		& ((self: Actor, Type: BP_Speaker_LE_C_Class) -> BP_Speaker_LE_C)
		& ((self: Actor, Type: DeathrunResetTeleporterComponent_Class) -> DeathrunResetTeleporterComponent)
		& ((self: Actor, Type: Trap_avoidLaserCorner_noCollision_Class) -> Trap_avoidLaserCorner_noCollision)
		& ((self: Actor, Type: Trap_avoidLaserCorner_blockAll_Class) -> Trap_avoidLaserCorner_blockAll)
		& ((self: Actor, Type: BP_Signs_3DTracking_Class) -> BP_Signs_3DTracking)
		& ((self: Actor, Type: BP_ScraprunWarningFX_Class) -> BP_ScraprunWarningFX)
		& ((self: Actor, Type: BP_Empty_Scene_Class) -> BP_Empty_Scene)
end

declare extern type Actor_Class with
end
declare Actor: Actor_Class

--- A SceneComponent has a transform and supports attachment, but has no rendering or collision capabilities.
--- Useful as a 'dummy' component in the hierarchy to offset others.
declare extern type SceneComponent with
	cast:
		((self: SceneComponent, Type: BoxComponent_Class) -> BoxComponent)
		& ((self: SceneComponent, Type: SphereComponent_Class) -> SphereComponent)
		& ((self: SceneComponent, Type: StaticMeshComponent_Class) -> StaticMeshComponent)
		& ((self: SceneComponent, Type: LuauBehavior_Class) -> LuauBehavior)
		& ((self: SceneComponent, Type: GrabbableComponent_Class) -> GrabbableComponent)
end

declare extern type SceneComponent_Class with
end
declare SceneComponent: SceneComponent_Class

--- A box generally used for simple collision. Bounds are rendered as lines in the editor.
declare extern type BoxComponent extends SceneComponent with
	--- The extents (radii dimensions) of the box *
	boxExtent: Vector
end

declare extern type BoxComponent_Class with
end
declare BoxComponent: BoxComponent_Class

--- A sphere generally used for simple collision. Bounds are rendered as lines in the editor.
declare extern type SphereComponent extends SceneComponent with
	--- The radius of the sphere *
	sphereRadius: float
end

declare extern type SphereComponent_Class with
end
declare SphereComponent: SphereComponent_Class

--- StaticMeshComponent is used to create an instance of a UStaticMesh.
--- A static mesh is a piece of geometry that consists of a static set of polygons.
declare extern type StaticMeshComponent extends SceneComponent with
end

declare extern type StaticMeshComponent_Class with
end
declare StaticMeshComponent: StaticMeshComponent_Class

--- The widget tree manages the collection of widgets in a blueprint widget.
declare extern type WidgetTree with
end

declare extern type WidgetTree_Class with
end
declare WidgetTree: WidgetTree_Class

--- This is the base class for all wrapped Slate controls that are exposed to UObjects.
declare extern type Widget with
	--- Sets the visibility of the widget.
	function setVisibility (self, InVisibility: SlateVisibility): nil
	--- Removes the widget from its parent widget.  If this widget was added to the player's screen or the viewport
	--- it will also be removed from those containers.
	function removeFromParent (self): nil
	cast:
		((self: Widget, Type: UserWidget_Class) -> UserWidget)
		& ((self: Widget, Type: PanelWidget_Class) -> PanelWidget)
		& ((self: Widget, Type: TextBlock_Class) -> TextBlock)
end

declare extern type Widget_Class with
end
declare Widget: Widget_Class

--- A widget that enables UI extensibility through WidgetBlueprint.
declare extern type UserWidget extends Widget with
	--- The widget tree contained inside this user widget initialized by the blueprint
	widgetTree: WidgetTree?
	--- Adds it to the game's viewport and fills the entire screen, unless SetDesiredSizeInViewport is called
	--- to explicitly set the size.
	--- @param ZOrder The higher the number, the more on top this widget will be.
	function addToViewport (self, ZOrder: int32): nil
	cast:
		((self: UserWidget, Type: DataTableEntry_Class) -> DataTableEntry)
		& ((self: UserWidget, Type: DataTableWidget_Class) -> DataTableWidget)
end

declare extern type UserWidget_Class with
end
declare UserWidget: UserWidget_Class

--- A simple static text widget.
--- No Children
--- Text
declare extern type TextBlock extends Widget with
	--- Directly sets the widget text.
	--- Warning: This will wipe any binding created for the Text property!
	--- @param InText The text to assign to the widget
	function setText (self, InText: Text): nil
end

declare extern type TextBlock_Class with
end
declare TextBlock: TextBlock_Class

--- The base class for all UMG panel widgets.  Panel widgets layout a collection of child widgets.
declare extern type PanelWidget extends Widget with
	--- Adds a new child widget to the container.  Returns the base slot type,
	--- requires casting to turn it into the type specific to the container.
	function addChild (self, Content: Widget?): PanelSlot?
	cast:
		((self: PanelWidget, Type: Button_Class) -> Button)
		& ((self: PanelWidget, Type: CheckBox_Class) -> CheckBox)
		& ((self: PanelWidget, Type: WidgetSwitcher_Class) -> WidgetSwitcher)
end

declare extern type PanelWidget_Class with
end
declare PanelWidget: PanelWidget_Class

--- The button is a click-able primitive widget to enable basic interaction, you
--- can place any other widget inside a button to make a more complex and
--- interesting click-able element in your UI.
--- Single Child
--- Clickable
declare extern type Button extends PanelWidget with
	onClicked: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Sets the color multiplier for the button background
	function setBackgroundColor (self, InBackgroundColor: LinearColor): nil
end

declare extern type Button_Class with
end
declare Button: Button_Class

--- The checkbox widget allows you to display a toggled state of 'unchecked', 'checked' and
--- 'indeterminable.  You can use the checkbox for a classic checkbox, or as a toggle button,
--- or as radio buttons.
--- Single Child
--- Toggle
declare extern type CheckBox extends PanelWidget with
	onCheckStateChanged: {
		Listen: (callback: (bIsChecked: bool) -> ()) -> number,
	}
	--- Sets the checked state.
	function setIsChecked (self, InIsChecked: bool): nil
	--- Returns true if the checkbox is currently checked
	function isChecked (self): bool
end

declare extern type CheckBox_Class with
end
declare CheckBox: CheckBox_Class

--- The base class for all Slots in UMG.
declare extern type PanelSlot with
	cast:
		((self: PanelSlot, Type: VerticalBoxSlot_Class) -> VerticalBoxSlot)
		& ((self: PanelSlot, Type: VerticalBoxSlot_Class) -> VerticalBoxSlot)
end

declare extern type PanelSlot_Class with
end
declare PanelSlot: PanelSlot_Class

--- The Slot for the UVerticalBox, contains the widget that is flowed vertically
declare extern type VerticalBoxSlot extends PanelSlot with
end

declare extern type VerticalBoxSlot_Class with
end
declare VerticalBoxSlot: VerticalBoxSlot_Class

--- A widget switcher is like a tab control, but without tabs. At most one widget is visible at time.
declare extern type WidgetSwitcher extends PanelWidget with
	--- Activates the widget and makes it the active index.
	function setActiveWidget (self, Widget: Widget?): nil
	--- Get a widget at the provided index
	function getWidgetAtIndex (self, Index: int32): Widget?
	--- Gets the number of widgets that this switcher manages.
	function getNumWidgets (self): int32
end

declare extern type WidgetSwitcher_Class with
end
declare WidgetSwitcher: WidgetSwitcher_Class

--- PlayerControllers are used by human players to control Pawns.
--- ControlRotation (accessed via GetControlRotation()), determines the aiming
--- orientation of the controlled Pawn.
--- In networked games, PlayerControllers exist on the server for every player-controlled pawn,
--- and also on the controlling client's machine. They do NOT exist on a client's
--- machine for pawns controlled by remote players elsewhere on the network.
declare extern type PlayerController extends Actor with
end

declare extern type PlayerController_Class with
end
declare PlayerController: PlayerController_Class

--- Ax Luau Component
declare extern type AxLuauComponent with
	cast:
		((self: AxLuauComponent, Type: AxReplicatedLuauComponent_Class) -> AxReplicatedLuauComponent)
end

declare extern type AxLuauComponent_Class with
	--- Get Component on Actor
	getComponentOnActor: (Actor: Actor?) -> AxLuauComponent?
end
declare AxLuauComponent: AxLuauComponent_Class

--- Ax Replicated Luau Component
declare extern type AxReplicatedLuauComponent extends AxLuauComponent with
	--- Get Server RPCs
	function getServerRPCs (self): Ref
	--- Get Server RPCCallbacks
	function getServerRPCCallbacks (self): Ref
	--- Get Replicated Props
	function getReplicatedProps (self): Ref
	--- Get on Rep Props
	function getOnRepProps (self): Ref
	--- Get Multicast RPCs
	function getMulticastRPCs (self): Ref
	--- Get Multicast RPCCallbacks
	function getMulticastRPCCallbacks (self): Ref
	--- Get Client RPCs
	function getClientRPCs (self): Ref
	--- Get Client RPCCallbacks
	function getClientRPCCallbacks (self): Ref
end

declare extern type AxReplicatedLuauComponent_Class with
end
declare AxReplicatedLuauComponent: AxReplicatedLuauComponent_Class

--- Luau Clock
declare extern type LuauClock with
end

declare extern type LuauClock_Class with
	--- Get a promise that will resolve in x seconds
	timeout: (seconds: float) -> Promise<float>
	--- Get the current world time
	getTime: () -> float
	--- Create Timer
	createTimer: (BetweenTime: float, Callable: Callable) -> int32
end
declare LuauClock: LuauClock_Class

--- Luau Network
declare extern type LuauNetwork with
end

declare extern type LuauNetwork_Class with
	--- Is Standalone
	isStandalone: () -> bool
	--- Is Server
	isServer: () -> bool
	--- Is Networked World
	isNetworkedWorld: () -> bool
	--- Is Listen Server
	isListenServer: () -> bool
	--- Is Dedicated Server
	isDedicatedServer: () -> bool
	--- Is Client
	isClient: () -> bool
	--- Has World Authority
	hasWorldAuthority: () -> bool
end
declare LuauNetwork: LuauNetwork_Class

--- Sandbox Stats Luau API
declare extern type Quests with
end

declare extern type Quests_Class with
	--- Event Number
	eventNumber: (PlayerID: int32, EventID: String, Number: int32) -> nil
	--- Event
	event: (PlayerID: int32, EventID: String) -> nil
	--- Complete
	complete: (PlayerID: int32, QuestID: String) -> nil
end
declare Quests: Quests_Class

--- Timed Quest Component
declare extern type TimedQuestComponent with
	timedQuestSpeeds: Array<TimedQuestSpeed>
end

declare extern type TimedQuestComponent_Class with
end
declare TimedQuestComponent: TimedQuestComponent_Class

--- Luau Behavior
declare extern type LuauBehavior extends SceneComponent with
	cast:
		((self: LuauBehavior, Type: A2Object_Class) -> A2Object)
		& ((self: LuauBehavior, Type: BallSpawnerComponent_Class) -> BallSpawnerComponent)
		& ((self: LuauBehavior, Type: BasicButtonComponent_Class) -> BasicButtonComponent)
		& ((self: LuauBehavior, Type: DataTableComponent_Class) -> DataTableComponent)
		& ((self: LuauBehavior, Type: DriftballControlPanelComponent_Class) -> DriftballControlPanelComponent)
		& ((self: LuauBehavior, Type: EventComponent_Class) -> EventComponent)
		& ((self: LuauBehavior, Type: GameStateManagerComponent_Class) -> GameStateManagerComponent)
		& ((self: LuauBehavior, Type: GameTimeComponent_Class) -> GameTimeComponent)
		& ((self: LuauBehavior, Type: GoalComponent_Class) -> GoalComponent)
		& ((self: LuauBehavior, Type: GoalieTrainingComponent_Class) -> GoalieTrainingComponent)
		& ((self: LuauBehavior, Type: GolfCupComponent_Class) -> GolfCupComponent)
		& ((self: LuauBehavior, Type: GolfScoreManagerComponent_Class) -> GolfScoreManagerComponent)
		& ((self: LuauBehavior, Type: PhysicalComponent_Class) -> PhysicalComponent)
		& ((self: LuauBehavior, Type: ScoreComponent_Class) -> ScoreComponent)
		& ((self: LuauBehavior, Type: ShootingTrainingComponent_Class) -> ShootingTrainingComponent)
		& ((self: LuauBehavior, Type: TeamBasedComponent_Class) -> TeamBasedComponent)
		& ((self: LuauBehavior, Type: TeamChangeComponent_Class) -> TeamChangeComponent)
		& ((self: LuauBehavior, Type: TicketManagerSpawnerComponent_Class) -> TicketManagerSpawnerComponent)
		& ((self: LuauBehavior, Type: TimerComponent_Class) -> TimerComponent)
		& ((self: LuauBehavior, Type: ToggleableComponent_Class) -> ToggleableComponent)
end

declare extern type LuauBehavior_Class with
end
declare LuauBehavior: LuauBehavior_Class

--- A2Object
declare extern type A2Object extends LuauBehavior with
	--- Get Game Rotation
	function getGameRotation (self): Quat
	--- Get Game Position
	function getGamePosition (self): Vector
end

declare extern type A2Object_Class with
end
declare A2Object: A2Object_Class

--- ASEMesh
declare extern type Mesh extends Actor with
end

declare extern type Mesh_Class with
end
declare Mesh: Mesh_Class

--- ASEMulti Mesh
declare extern type MultiMesh extends Actor with
end

declare extern type MultiMesh_Class with
end
declare MultiMesh: MultiMesh_Class

--- Gamemodes Manager
declare extern type Gamemodes with
end

declare extern type Gamemodes_Class with
	--- These have to be called from authority
	unloadGamemodeFromSlot: (SlotID: String) -> nil
	--- These have to be called from authority
	loadGamemodeIntoSlot: (SlotID: String, DataSourceString: String) -> nil
	--- Get Gamemode
	getGamemode: (SlotID: String) -> GamemodeExternalState?
end
declare Gamemodes: Gamemodes_Class

--- Module Slot
declare extern type ModuleSlot extends Actor with
	bUseRollbackNetcode: bool
	bAllowPlayerGrabbingSameTeam: bool
	bAllowPlayerGrabbingOtherTeam: bool
	bAllowPlayerTackling: bool
	--- This actual value is never used, only as a proxy for allowing the getter to work
	transform: Transform
	slotId: String
end

declare extern type ModuleSlot_Class with
end
declare ModuleSlot: ModuleSlot_Class

--- Module State External Lua API
declare extern type GamemodeExternalState with
	--- Set String Config Variable
	function setStringConfigVariable (self, VariableName: String, Value: String): nil
	--- Set Number Config Variable
	function setNumberConfigVariable (self, VariableName: String, Value: float): nil
	--- Set Bool Config Variable
	function setBoolConfigVariable (self, VariableName: String, Value: bool): nil
	--- Get Team Score
	function getTeamScore (self, TeamNum: float): float
	--- Get Team Rounds Won
	function getTeamRoundsWon (self, TeamNum: int32): float
	--- Get String Config Variable
	function getStringConfigVariable (self, VariableName: String): String
	--- Get Number Config Variable
	function getNumberConfigVariable (self, VariableName: String): float
	--- Get Module Slot Up Vector
	function getModuleSlotUpVector (self): Vector
	--- Get Module Slot Right Vector
	function getModuleSlotRightVector (self): Vector
	--- Get Module Slot Forward Vector
	function getModuleSlotForwardVector (self): Vector
	--- Get Bool Config Variable
	function getBoolConfigVariable (self, VariableName: String): bool
end

declare extern type GamemodeExternalState_Class with
end
declare GamemodeExternalState: GamemodeExternalState_Class

--- Module State Lua API
declare extern type GamemodeState with
	onConfigChanged: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Some environments have effects that respond to the "State" of your gamemode. This is used to tell the environment that a "Gamemode" has stopped.
	function stopGame (self): nil
	--- Some environments have effects that respond to the "State" of your gamemode. This is used to tell the environment that a "Gamemode" has started.
	function startGame (self): nil
	--- Shuffle Teams
	function shuffleTeams (self): nil
	--- Set Team Score
	function setTeamScore (self, TeamNum: int32, Score: int32): nil
	--- Set Team Rounds Won
	function setTeamRoundsWon (self, TeamNum: int32, Rounds: int32): nil
	--- Set Team Max Size
	function setTeamMaxSize (self, TeamNum: String, MaxSize: int32): nil
	--- Set String Variable
	function setStringVariable (self, EventName: String, String: String): nil
	--- Set String Config Variable
	function setStringConfigVariable (self, VariableName: String, Value: String): nil
	--- Set Quest Completed for All Players on Team
	function setQuestCompletedForAllPlayersOnTeam (self, TeamIndex: int32, String: String): nil
	--- Set Quest Completed for All Players
	function setQuestCompletedForAllPlayers (self, String: String): nil
	--- Set Number Variable
	function setNumberVariable (self, EventName: String, Value: float): nil
	--- Set Number Config Variable
	function setNumberConfigVariable (self, VariableName: String, Value: float): nil
	--- Set Fanfare Active
	function setFanfareActive (self, bNewIsActive: bool): nil
	--- Set Bool Variable
	function setBoolVariable (self, EventName: String, Value: bool): nil
	--- Set Bool Config Variable
	function setBoolConfigVariable (self, VariableName: String, Value: bool): nil
	--- Post Results
	function postResults (self, String: String): nil
	--- Sends a custom event to the station dashboard. Only works on dedicated servers, and calls are rate limited.
	function postDashboardEvent (self, EventType: String, EventData: String): nil
	--- This is only going to be accurate if called on the server.
	--- In order to get the replicated server world time from a client,
	--- use the VRPawn function GetServerWorldTime
	function getTimeSeconds (self): double
	--- Get Team Colors Array
	function getTeamColorsArray (self): Array<TeamColor>
	--- Get String Config Variable
	function getStringConfigVariable (self, EventName: String): String
	--- Get Number Config Variable
	function getNumberConfigVariable (self, EventName: String): float
	--- Get Module Slot Up Vector
	function getModuleSlotUpVector (self): Vector
	--- Get Module Slot Transform
	function getModuleSlotTransform (self): Transform
	--- Get Module Slot Rotation
	function getModuleSlotRotation (self): Quat
	--- Get Module Slot Right Vector
	function getModuleSlotRightVector (self): Vector
	--- Get Module Slot Location
	function getModuleSlotLocation (self): Vector
	--- Get Module Slot Id
	function getModuleSlotId (self): String
	--- Get Module Slot Forward Vector
	function getModuleSlotForwardVector (self): Vector
	--- Get Is Game Running
	function getIsGameRunning (self): nil
	--- Get Bool Config Variable
	function getBoolConfigVariable (self, EventName: String): bool
	--- Get All Player IDs on Team
	function getAllPlayerIDsOnTeam (self, TeamNum: int32): Array<int32>
	--- Emit Stat Event for All Players on Team
	function emitStatEventForAllPlayersOnTeam (self, TeamIndex: int32, String: String, I: int32): nil
	--- Emit Stat Event for All Players
	function emitStatEventForAllPlayers (self, String: String, I: int32): nil
	--- Broadcast Event String
	function broadcastEventString (self, EventName: String, String: String): nil
	--- Broadcast Event Number
	function broadcastEventNumber (self, EventName: String, Value: float): nil
	--- Broadcast Event Bool
	function broadcastEventBool (self, EventName: String, Value: bool): nil
	--- Broadcast Event
	function broadcastEvent (self, EventName: String): nil
end

declare extern type GamemodeState_Class with
end
declare GamemodeState: GamemodeState_Class
declare Gamemode: GamemodeState

--- Ticket Manager
declare extern type TicketManager extends Actor with
end

declare extern type TicketManager_Class with
end
declare TicketManager: TicketManager_Class

--- Helper class to manage downloadable content.
--- This class facilities fetching information about mods, chunks, and files, as well as downloading and applying binary patches.
declare extern type DLCManager with
	--- Wait on DLCManager Ready
	function waitOnDLCManagerReady (self): Promise<bool>
	--- Uninstall function called from Luau
	function uninstall (self, ContentType: AxDLCType, ContentName: String): Promise<bool>
	--- Load Map from Soft Object Path
	function loadMapFromSoftObjectPath (self, MapPath: SoftObjectPath): bool
	--- Load asset asynchronously from Luau script
	function loadAssetFromPathSynchronous (self, AssetPath: SoftObjectPath): Promise<bool>
	--- Load asset asynchronously from Luau script
	function loadAssetFromPathAsynchronous (self, AssetPath: SoftObjectPath): Promise<bool>
	--- Returns true if there are any in-flight install requests.
	function isBusy (self): bool
	--- Install function called from Luau
	function install (self, ContentType: AxDLCType, ContentName: String, Version: String): Promise<bool>
	--- Cancels all in-flight install requests.
	--- Each request is canceled as if CancelContentRequest were called individually.
	function cancelAllRequests (self): nil
	--- Cancel function called from Luau
	function cancel (self, ContentType: AxDLCType, ContentName: String): Promise<bool>
end

declare extern type DLCManager_Class with
	--- Get DLCManager
	getDLCManager: () -> DLCManager?
end
declare DLCManager: DLCManager_Class

--- Ax Auth State Machine
declare extern type AxAuthStateMachine with
	authStateMachineFlowCompleteDynDelegate: {
		Listen: (callback: (bSuccess: bool, error: String) -> ()) -> number,
	}
	--- Begin
	function begin (self): nil
	cast:
		((self: AxAuthStateMachine, Type: AxEOSAuthStateMachine_Class) -> AxEOSAuthStateMachine)
		& ((self: AxAuthStateMachine, Type: AxMothershipAuthStateMachine_Class) -> AxMothershipAuthStateMachine)
end

declare extern type AxAuthStateMachine_Class with
end
declare AxAuthStateMachine: AxAuthStateMachine_Class

--- Ax Auth Subsystem
declare extern type AxAuthSubsystem with
	--- Login
	function login (self): nil
	--- Is Mothership Logged In
	function isMothershipLoggedIn (self): bool
	--- Forgets the current Mothership login so the next Login() runs the full flow again, and re-arms the
	--- auto-retry a previous GiveUpMothershipLogin halted. A flow already in flight is left to finish.
	function invalidateMothershipLogin (self): nil
	--- Called by the UI when the player chooses to continue offline after a Mothership
	--- login failure. Halts the SDK-driven auto-retry loop until the next successful login.
	function giveUpMothershipLogin (self): nil
end

declare extern type AxAuthSubsystem_Class with
	--- Get from World
	getFromWorld: () -> AxAuthSubsystem?
end
declare AxAuthSubsystem: AxAuthSubsystem_Class

--- Ax EOSAuth State Machine
declare extern type AxEOSAuthStateMachine extends AxAuthStateMachine with
end

declare extern type AxEOSAuthStateMachine_Class with
	--- Get from World
	getFromWorld: () -> AxEOSAuthStateMachine?
end
declare AxEOSAuthStateMachine: AxEOSAuthStateMachine_Class

--- Ax Mothership Auth State Machine
declare extern type AxMothershipAuthStateMachine extends AxAuthStateMachine with
end

declare extern type AxMothershipAuthStateMachine_Class with
	--- Get from World
	getFromWorld: () -> AxMothershipAuthStateMachine?
end
declare AxMothershipAuthStateMachine: AxMothershipAuthStateMachine_Class

--- Ax Mothership DLCSubsystem
declare extern type AxMothershipDLCSubsystem with
end

declare extern type AxMothershipDLCSubsystem_Class with
end
declare AxMothershipDLCSubsystem: AxMothershipDLCSubsystem_Class

--- Variant of the push button without a cooldown that can be held down. Also measures how much it is being pressed.
declare extern type AnalogButton extends Actor with
	--- How fast the button moves back to initial position.
	returnSpeed: float
	--- T value the press must exceed to trigger a press event.
	pressDeadZone: float
	--- T value the press must drop below to trigger a release.
	releaseDeadZone: float
	onButtonPressedServer: {
		Listen: (callback: (button: AnalogButton, vRPawn: VRPawn) -> ()) -> number,
	}
	onButtonPressedClient: {
		Listen: (callback: (button: AnalogButton, vRPawn: VRPawn) -> ()) -> number,
	}
	onButtonReleasedServer: {
		Listen: (callback: (button: AnalogButton) -> ()) -> number,
	}
	onButtonReleasedClient: {
		Listen: (callback: (button: AnalogButton) -> ()) -> number,
	}
	onButtonPressureChangedClient: {
		Listen: (callback: (button: AnalogButton, vRPawn: VRPawn, t: float) -> ()) -> number,
	}
end

declare extern type AnalogButton_Class with
end
declare AnalogButton: AnalogButton_Class

--- Dynamic push button that acts locally.
declare extern type A2CrankActor extends Actor with
	minAllowedRotation: double
	maxAllowedRotation: double
	onCrankRotationChangedServer: {
		Listen: (callback: (currentRotation: double, delta: double, t: double) -> ()) -> number,
	}
	onCrankHitEdgeServer: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Reset
	function reset (self): nil
	cast:
		((self: A2CrankActor, Type: BP_Crank_Class) -> BP_Crank)
end

declare extern type A2CrankActor_Class with
end
declare A2CrankActor: A2CrankActor_Class

--- A2Gatling Ball Gun
declare extern type A2GatlingBallGun extends Actor with
	--- How much ammo should the gun start with? Developer is responsible for dealing with the shots that are fired, don't forget them!
	maxAmmoCount: int32
	--- Time between shots in seconds. Affects all fire modes.
	fireRate: float
	--- The speed at which the shot is fired.
	shotSpeed: float
	--- How long it takes in seconds to reload per bullet.
	reloadSpeedPerBullet: float
	--- Seconds after release before a free gun returns to its placed transform. Regrabbing cancels the return.
	freeGunReturnDelaySeconds: float
	--- Projectile radius multiplier for the free gun. 1 preserves the original projectile size. Applied on the next shot.
	ballSizeScale: float
	--- Whether ball impacts release this gun. Only applies to the free gun variant.
	bDropWhenHit: bool
	onGunReleasedOnServer: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Set Rotation
	function setRotation (self, NewRotation: Quat): nil
	--- Set Location
	function setLocation (self, NewLocation: Vector): nil
end

declare extern type A2GatlingBallGun_Class with
end
declare A2GatlingBallGun: A2GatlingBallGun_Class

--- A2Ghost Ship Manager Actor
declare extern type A2GhostShipManagerActor extends Actor with
	onPlayerHypercubesUpdated: {
		Listen: (callback: (player: VRPawn, total: int32, delta: int32) -> ()) -> number,
	}
	onPlayerCrystalsUpdated: {
		Listen: (callback: (player: VRPawn, total: int32, delta: int32) -> ()) -> number,
	}
	onPlayerExtracted: {
		Listen: (callback: (player: VRPawn, reward: int32) -> ()) -> number,
	}
	onPlayerExtractionFailed: {
		Listen: (callback: (player: VRPawn) -> ()) -> number,
	}
	--- Start Game
	function startGame (self): nil
	--- Spend time crystals from the player's inventory. Returns true if successful.
	function spendTimeCrystals (self, Player: VRPawn?, Quantity: int32): bool
	--- Remove Extracting Player
	function removeExtractingPlayer (self, Player: VRPawn?): nil
	--- Register Player
	function registerPlayer (self, Player: VRPawn?): nil
	--- Returns the quantity of time crystals in the player's Ghost Ship inventory.
	function getTimeCrystalQuantity (self, Player: VRPawn?): int32
	--- Returns the quantity of hypercubes in the player's Ghost Ship inventory.
	function getHypercubesQuantity (self, Player: VRPawn?): int32
	--- End Game
	function endGame (self): nil
	--- Add Extracting Player
	function addExtractingPlayer (self, Player: VRPawn?): nil
end

declare extern type A2GhostShipManagerActor_Class with
	--- Returns the current module slot's associated A2GhostShipManger or null if there is none.
	getFromModuleSlot: (SlotId: String) -> A2GhostShipManagerActor?
end
declare A2GhostShipManagerActor: A2GhostShipManagerActor_Class

--- A2Gravity Component
declare extern type A2GravityComponent with
	--- Gravity acceleration vector in world space, in cm/s^2. Points in the local "down" direction. Zero in zero-g zones; check `strength ~= 0` before using as a direction. Magnitude equals `strength`.
	gravity: Vector
	--- Magnitude of `gravity` in cm/s^2. 0 in zero-g zones; positive in artificial-gravity zones. Guard with `if gravity.strength ~= 0` before using `upDirection` / `upRotation` to orient the camera.
	strength: float
	--- Unit-length vector pointing in the local "up" direction (opposite of `gravity`). Use this as the up axis so camera roll matches the local gravity. Falls back to a default in zero-g zones.
	upDirection: Vector
	--- Rotation that maps the global up vector (0, 0, 1) onto `upDirection`. Multiply known directions by this quaternion to rotate them into the current gravity frame.
	upRotation: Quat
	--- Is Zero G
	function isZeroG (self): bool
	--- Is Affected by Orientation Gravity
	function isAffectedByOrientationGravity (self): bool
	--- Get Orientation Gravity Target Up Vector
	function getOrientationGravityTargetUpVector (self): Vector
	--- Get Last Gravity Dir
	function getLastGravityDir (self): Vector
	--- Get Gravity Scale
	function getGravityScale (self): float
	--- Get Gravity Dir
	function getGravityDir (self): Vector
end

declare extern type A2GravityComponent_Class with
end
declare A2GravityComponent: A2GravityComponent_Class

--- A2Player Entity
declare extern type A2PlayerEntity with
	--- Get Latest Data Luau
	function getLatestDataLuau (self): ReplicatedFrequentData
end

declare extern type A2PlayerEntity_Class with
end
declare A2PlayerEntity: A2PlayerEntity_Class

--- A2Player Team Component
declare extern type A2PlayerTeamComponent with
	recentModuleSlot: ModuleSlot?
	ejectionDirection: Vector
	previousTeamIndex: int32
	reservedPawnTeamIndex: int8
	slotID: String
	pawnCurrentTicket: int32
	ticketCheckSuccess: {
		Listen: (callback: () -> ()) -> number,
	}
	ticketCheckFailure: {
		Listen: (callback: () -> ()) -> number,
	}
	ticketGiveSuccess: {
		Listen: (callback: () -> ()) -> number,
	}
	ticketGiveFailure: {
		Listen: (callback: () -> ()) -> number,
	}
	teamClearSuccess: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Set Pawn Team Index
	function setPawnTeamIndex (self, NewTeamIndex: int32): nil
	--- Set Pawn Current Ticket
	function setPawnCurrentTicket (self, CurrentTicket: int32): nil
	--- Set Color and Team Index
	function setColorAndTeamIndex (self, NewCurrentColor: TeamColor, NewTeamIndex: int8): nil
	--- Get Pawn Team Index
	function getPawnTeamIndex (self): int8
	--- Get Pawn Preferred Team
	function getPawnPreferredTeam (self): TeamColor
	--- Get Pawn ID
	function getPawnID (self): int32
	--- Get Pawn Current Team Color
	function getPawnCurrentTeamColor (self): TeamColor
	--- Clear Team
	function clearTeam (self): nil
end

declare extern type A2PlayerTeamComponent_Class with
end
declare A2PlayerTeamComponent: A2PlayerTeamComponent_Class

--- Box collision which encompasses a zone for detecting which zone a player may be inside.
declare extern type A2PresenceZone extends Actor with
	zoneName: String
	cast:
		((self: A2PresenceZone, Type: BP_PresenceZone_Class) -> BP_PresenceZone)
end

declare extern type A2PresenceZone_Class with
end
declare A2PresenceZone: A2PresenceZone_Class

--- Dynamic push button that acts locally. If you need a version that can function server side and replicate, see
--- A2ReplicatedPushButtonActor.
declare extern type PushButton extends Actor with
	--- How long to wait once the button is triggered before allowing it to trigger again.
	cooldown: float
	--- Whether button press events will trigger only if the player is participating in this game mode.
	bRequireGamemodeParticipation: bool
	--- How fast the button moves back to initial position once cooled down.
	returnSpeed: float
	onPushButtonTriggeredLocally: {
		Listen: (callback: (button: PushButton, vRPawn: VRPawn) -> ()) -> number,
	}
	--- Use to test triggering locally from Luau.
	function triggerLocally (self): nil
	cast:
		((self: PushButton, Type: A2ProgressionStartingLine_Class) -> A2ProgressionStartingLine)
		& ((self: PushButton, Type: A2ReplicatedPushButtonActor_Class) -> A2ReplicatedPushButtonActor)
end

declare extern type PushButton_Class with
end
declare PushButton: PushButton_Class

--- A2Progression Course
declare extern type ProgressionCourse extends Actor with
	targetQuest: ProgressionQuestReference
	targetCourse: Course?
	tiers: Array<TieredCourseReward>
end

declare extern type ProgressionCourse_Class with
end
declare ProgressionCourse: ProgressionCourse_Class

--- A2Progression Starting Line
declare extern type A2ProgressionStartingLine extends PushButton with
	targetQuest: ProgressionQuestReference
end

declare extern type A2ProgressionStartingLine_Class with
end
declare A2ProgressionStartingLine: A2ProgressionStartingLine_Class

--- Takes 'inputs' from a remote controller and applies forces to
--- ball to drive it according to input. Ensures only owner can do controls.
declare extern type A2RemoteControlBallReceiver with
	ballAcceleration: float
	ballDrag: float
end

declare extern type A2RemoteControlBallReceiver_Class with
end
declare A2RemoteControlBallReceiver: A2RemoteControlBallReceiver_Class

--- A2Remote Control Ball Transmitter
declare extern type A2RemoteControlBallTransmitter extends Actor with
	ballToDrive: ComponentReference<A2RemoteControlBallReceiver>
	cast:
		((self: A2RemoteControlBallTransmitter, Type: BP_RemoteTransmitter_Joystick_Class) -> BP_RemoteTransmitter_Joystick)
end

declare extern type A2RemoteControlBallTransmitter_Class with
end
declare A2RemoteControlBallTransmitter: A2RemoteControlBallTransmitter_Class

--- A2Replay System
declare extern type Replay with
end

declare extern type Replay_Class with
	--- Unloads a replay by its index.
	unloadByIndex: (Index: int32) -> nil
	--- Unloads all currently loaded replays.
	unloadAll: () -> nil
	--- Stops recording the current replay file. Returns true if recording stopped, false otherwise (e.g., if Luau replay control is disabled).
	stopRecording: () -> bool
	--- Starts recording a replay file with an automatic file name. Returns true if recording started, false otherwise (e.g., if Luau replay control is disabled).
	startRecording: () -> bool
	--- Call every tick to keep the frame visible
	showFrame: (Frame: ReplayFrame) -> nil
	--- Deprecated, use Load
	loadSubsampled: (FileName: String, PlaybackSubsampleHz: float) -> ReplayBuffer?
	--- Loads a replay from the given fileName inside the standard replays folder. Returns a Replay object.
	load: (FileName: String) -> ReplayBuffer?
	--- Returns a list of all replay files that have been loaded.
	listLoaded: () -> Array<String>
	--- Returns a list of all replay files in the standard replays folder.
	listAll: () -> Array<String>
	--- Gets a loaded replay by its index. Returns a Replay object or nil if the index is invalid.
	getByIndex: (Index: int32) -> ReplayBuffer?
end
declare Replay: Replay_Class

--- Replicated version of the push button that shares the cooldown so that the button can be throttled with multiple
--- people pushing it.
declare extern type A2ReplicatedPushButtonActor extends PushButton with
	onPushButtonTriggeredOnServer: {
		Listen: (callback: (button: PushButton, vRPawn: VRPawn) -> ()) -> number,
	}
	--- [Server] Forces the cooldown to 0 on the server and replicates to all clients.
	function clearCooldownFromServer (self): nil
	cast:
		((self: A2ReplicatedPushButtonActor, Type: BP_PushButton_Class) -> BP_PushButton)
end

declare extern type A2ReplicatedPushButtonActor_Class with
end
declare A2ReplicatedPushButtonActor: A2ReplicatedPushButtonActor_Class

--- A2Sound Player
declare extern type A2SoundPlayer extends Actor with
	--- This property can be set on the server to mute the sound player for everybody.
	bServerMuted: bool
	--- Players outside of this radius will never post an audio event.
	audioSphereRadius: float
	bAudioSphereHidden: bool
	--- This property will scale every sound's attenuation. Default is 1.0. For example, if you play a sound
	---       and it sounds very quiet, try raising this value.
	attenuationScalingFactor: float
	--- If this is true, the sound player will automatically start a music track and queue another at random when it's finished.
	bAutoQueueMusic: bool
	musicFinishedPlayingOnServer: {
		Listen: (callback: () -> ()) -> number,
	}
	--- This function should only be called from luau on clients. It will do nothing if called on the server.
	---       If you want to stop all sounds on the server and replicate that to clients, use PlayMusic(-1) and PlaySound(-1).
	function stopAllSounds (self): nil
	--- This function should only be called from luau on clients. It will do nothing if called on the server.
	---       If you want to stop music on the server and replicate that to clients, use PlayMusic(-1).
	function stopAllMusic (self): nil
	--- This function should only be called on the server. It will skip the current music track.
	function skipMusic (self): nil
	--- This function is meant to only ever be called on the server. It will mute the sound player for everyone.
	function setServerMuted (self, bNewMuted: bool): nil
	--- This function is meant to only ever be called on clients. It will mute the sound player but only for that client.
	function setLocallyMuted (self, bNewMuted: bool): nil
	--- This function should only be called on the server. It will queue the given music track.
	function queueMusic (self, MusicIndex: int32): nil
	--- Available OneShots:
	---       0 - Play_Ball_Launched
	---       1 - Play_10sec_Countdown_SFX_AfterGoal
	---       2 - Play_10sec_Countdown_SFX_GameEnd
	---       3 - Play_10sec_Countdown_SFX_GameEnd_Scraprun
	---       4 - Play_10sec_Countdown_SFX_GameStart
	---       5 - Play_10sec_Countdown_SFX_GameStart_Scraprun
	---       6 - Play_BadmingtonRacket_Hit
	---       7 - Play_BadmingtonRacket_OnPull
	---       8 - Play_BadmingtonRacket_OnRelease
	---       9 - Play_BadmingtonRacket_SwitchHand
	---       10 - Play_BadmintonRacket_Swing
	---       11 - Play_Ball_Collision
	---       12 - Play_Ball_Collision_VolleyballTile
	---       13 - Play_Ball_Collision_Wall
	---       14 - Play_Ball_Enters_Golf_Hole
	---       15 - Play_Ball_Hit_GolfClub
	---       16 - Play_Ball_Player_Hand_Hit
	---       17 - Play_Ball_Tackleball_Start_Launch
	---       18 - Play_BallStolen_alert_stinger_03
	---       19 - Play_BaseballBat_Big_Hit
	---       20 - Play_BaseballBat_Big_OnPull
	---       21 - Play_BaseballBat_Big_OnRelease
	---       22 - Play_BaseballBat_Big_Swing
	---       23 - Play_BaseballBat_Big_SwitchHand
	---       24 - Play_BaseballBat_Bolted_Hit
	---       25 - Play_BaseballBat_Bolted_OnPull
	---       26 - Play_BaseBallBat_Bolted_OnRelease
	---       27 - Play_BaseBallBat_Bolted_Swing
	---       28 - Play_BaseBallBat_Bolted_SwitchHand
	---       29 - Play_BasiliskBroom_OnPull
	---       30 - Play_BasiliskBroom_OnRelease
	---       31 - Play_BladeHitsFloor
	---       32 - Play_BoostPad_Deploy
	---       33 - Play_BoostPad_Jump
	---       34 - Play_BoostPad_OnPull
	---       35 - Play_BoostPad_OnRelease
	---       36 - Play_CameraShutter
	---       37 - Play_Cat_Hiss
	---       38 - Play_Cat_Meow1
	---       39 - Play_Cat_Meow2
	---       40 - Play_Cat_Meow3
	---       41 - Play_Cat_Meow4
	---       42 - Play_Cat_Meow5
	---       43 - Play_Cat_Purr_01
	---       44 - Play_Cat_Purr_02
	---       45 - Play_Cat_Screech2
	---       46 - Play_Cat_Screech3
	---       47 - Play_Challenge_Start
	---       48 - Play_ChunkyDoorOpeningDouble
	---       49 - Play_ChunkyDoorOpeningSingle
	---       50 - Play_ChunkyDoorOpeningSingleQuiet
	---       51 - Play_ChunkySwitch
	---       52 - Play_ClandestineMeeting
	---       53 - Play_CTB_CelebrationFireworks
	---       54 - Play_CTB_Match_End
	---       55 - Play_CTB_Match_Start
	---       56 - Play_CTB_PlayerJoin_Confirm
	---       57 - Play_CTB_PlayerJoin_Prompt
	---       58 - Play_CTB_PlayerQuit_Confirm
	---       59 - Play_CTB_SFX_FlagPlanted_v1
	---       60 - Play_CTB_SFX_FlagReturned_v1
	---       61 - Play_CTB_SFX_FlagStolen_v1
	---       62 - Play_CTB_Team_Score
	---       63 - Play_CTB_VO_InvalidPlacement_1Flag
	---       64 - Play_CTB_VO_NextPointWins_2Flags
	---       65 - Play_CTB_VO_OnePtFromVictoryBlue_2Flags
	---       66 - Play_CTB_VO_OnePtFromVictoryRed_2Flags
	---       67 - Play_CTB_VO_PointBlue_2Flags
	---       68 - Play_CTB_VO_PointRed_2Flags
	---       69 - Play_CTB_VO_PressButtonToJoin_1Flag
	---       70 - Play_CTB_VO_RestrictedArea_1Flag
	---       71 - Play_DeathScreenExplosion
	---       72 - Play_DoorOpen2
	---       73 - Play_Error
	---       74 - Play_Fireworks
	---       75 - Play_Goal_Miss_Bounce_1
	---       76 - Play_Goal_Score
	---       77 - Play_GravityDown_HighToLow
	---       78 - Play_GravityDown_HighToMid
	---       79 - Play_GravityDown_MedToLow
	---       80 - Play_GravityOn
	---       81 - Play_Grenade_Cancel
	---       82 - Play_Grenade_Gravity_Explosion
	---       83 - Play_Grenade_Impulse_Explosion
	---       84 - Play_Grenade_Throw
	---       85 - Play_Player_HighFive
	---       86 - Play_Player_Tackle
	---       87 - Play_PodPowerUp
	---       88 - Play_Positive_Feedback
	---       89 - Play_ReactorPowerDown
	---       90 - Play_Reward_Shower_Driftium
	---       91 - Play_Reward_Shower_Hypercubes
	---       92 - Play_Reward_Shower_Joules
	---       93 - Play_RoboRoach_Deposit
	---       94 - Play_RoboRoach_Success
	---       95 - Play_Scraprun_Airlock_Close_Double
	---       96 - Play_Scraprun_Airlock_Close_Single
	---       97 - Play_Scraprun_Airlock_Open_Double
	---       98 - Play_Scraprun_Airlock_Open_Single
	---       99 - Play_Scraprun_Cannon_Fire
	---       100 - Play_Scraprun_Teleport
	---       101 - Play_SlimeShoot
	---       102 - Play_SlimeSplat
	---       103 - Play_SpinalServe_Laugh
	---       104 - Play_Stickers_OnStick
	---       105 - Play_Tether_PullOut
	---       106 - Play_Training_Ball_Spawn
	---       107 - Play_Training_Ball_Through_Ring
	---       108 - Play_Training_Failure
	---       109 - Play_Training_Player_Through_Ring
	---       110 - Play_Training_Success
	---       111 - Play_UI_GripBroken
	---       112 - Play_UI_CurrencyError
	---       113 - Play_UI_Simple_Doon
	---       114 - Play_Lightswitch
	function playSound (self, SoundIndex: int32): nil
	--- This function should only be called on the server. It will play the next music track in queue.
	function playNextMusicInQueue (self): nil
	--- Available Music:
	---       0 - Play_ODR_Music_DriftballDistrict
	---       1 - Play_ODR_Music_Global_Exterior
	---       2 - Play_ODR_Music_GravityDance_Speakers
	---       3 - Play_ODR_Music_ParkourDistrict
	---       4 - Play_ODR_Music_ParkourDistrict_02
	---       5 - Play_ODR_Music_ParkourDistrict_02_Alt
	---       6 - Play_ODR_Music_ClubDistrict_01_Speakers
	---       7 - Play_ODR_Music_ClubDistrict_02_Speakers
	---       8 - Play_ODR_Music_IntergalacticDrifting_Speakers
	function playMusic (self, MusicIndex: int32): nil
	--- This function should only be called from luau on clients. It will do nothing if called on the server.
	---       If you want to stop music on the server and replicate that to clients, use PlayMusic(-1).
	function fadeAndStopAllMusic (self): nil
	--- This function should only be called on the server. It will pick a random music track to add to the queue.
	function addRandomMusicToQueue (self): nil
end

declare extern type A2SoundPlayer_Class with
end
declare A2SoundPlayer: A2SoundPlayer_Class

--- A2Trial Item Subsystem
declare extern type A2TrialItemSubsystem with
	--- Unequip all wieldables from a given player. Can be restored by calling RemoveItems.
	function unequipWieldables (self, Pawn: VRPawn?): nil
	--- Temporarily remove a cosmetic from a player at a given item slot. Can be restored by calling RemoveItems.
	function unequipItem (self, Pawn: VRPawn?, ItemSlot: int32): nil
	--- Remove all granted trial items, and restore previously equipped cosmetics.
	function removeItems (self, Pawn: VRPawn?): nil
	--- Grant a temporary cosmetic to a player given ID and item slot.
	function grantItem (self, Pawn: VRPawn?, ItemId: String, ItemSlot: int32): nil
end

declare extern type A2TrialItemSubsystem_Class with
	--- Get
	get: () -> A2TrialItemSubsystem?
end
declare A2TrialItemSubsystem: A2TrialItemSubsystem_Class

--- Disc Entity
declare extern type DiscEntity extends Actor with
	rollbackRecentPlayerHit: int32
	rollbackRecentPlayerHitTime: double
	rollbackPreviousPlayerHit: int32
	gravityComponent: A2GravityComponent?
	movementComponent: PropMovementComponent?
	onGoToSleep: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Un Freeze
	function unFreeze (self, reenableSimulation: bool): nil
	--- Take Ownership Of Personal Ball
	function takeOwnershipOfPersonalBall (self): nil
	--- Set Visibility Of Disc Components
	function setVisibilityOfDiscComponents (self, newVisibility: bool): nil
	--- Set Velocity
	function setVelocity (self, vel: Vector): nil
	--- Set Radius
	function setRadius (self, NewRadius: float): nil
	--- Set Owner Server
	function setOwnerServer (self): nil
	--- Set Enable HUDIndicator 2
	function setEnableHUDIndicator2 (self, Enable: bool): nil
	--- Set Enable HUDIndicator
	function setEnableHUDIndicator (self, Enable: bool): nil
	--- Set Angular Velocity
	function setAngularVelocity (self, vel: Vector): nil
	--- Server Set Velocity
	function server_SetVelocity (self, vel: Vector): nil
	--- Get Last Gravity Direction
	function getLastGravityDirection (self): Vector
	--- Get Gravity Direction
	function getGravityDirection (self): Vector
	--- Get Forward Vector Luau
	function getForwardVectorLuau (self): Vector
	--- Get Disc Velocity
	function getDiscVelocity (self): Vector
	--- Get Disc Position
	function getDiscPosition (self): Vector
	--- Freeze
	function freeze (self, hideOutline: bool, freezeGrabbable: bool): nil
	cast:
		((self: DiscEntity, Type: BP_Explosion_Class) -> BP_Explosion)
		& ((self: DiscEntity, Type: BP_RemoteControlBall_Class) -> BP_RemoteControlBall)
		& ((self: DiscEntity, Type: BP_GolfBallDisplay_C_Class) -> BP_GolfBallDisplay_C)
end

declare extern type DiscEntity_Class with
end
declare DiscEntity: DiscEntity_Class

--- Ball Spawner Component
declare extern type BallSpawnerComponent extends LuauBehavior with
	--- Magic Documentation for Disc property on BallSpawnerComponent
	disc: DiscEntity?
	listenForBallGrounded: bool
	bListeningToBallRolling: bool
	discWasSpawned: {
		Listen: (callback: () -> ()) -> number,
	}
	discBeingDestroyed: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	discSpawnedFromLocal: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	discWasSpawnedWithDiscArg: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	onBallGrounded: {
		Listen: (callback: () -> ()) -> number,
	}
	playerHitLuau: {
		Listen: (callback: (disc: DiscEntity, data: LuauPhysicsObjectData) -> ()) -> number,
	}
	--- Stop Listening for Ball Grounded
	function stopListeningForBallGrounded (self): nil
	--- Spawn a ball for a player that only they can interact with
	--- @param PlayerIndex The Target Player Index
	function spawnSinglePersonalBall (self, PlayerIndex: int32): nil
	--- Spawn a ball for a player that only they can interact with
	--- @param PlayerIndex The Target Player Index
	--- @param bShouldKillOtherPersonalBalls if we should automatically remove all other personal balls for this player. defaulted to true
	--- @param bCanSpawnMany if we should be able to spawn many balls from one spawner or remove the old ball when spawning a new ball. defaulted to false
	function spawnPersonalBall (self, PlayerIndex: BallSpawnParameters, bShouldKillOtherPersonalBalls: bool, bCanSpawnMany: bool): DiscEntity?
	--- Spawn Ball with Parameters
	function spawnBallWithParameters (self, Parameters: BallSpawnParameters): Promise<DiscEntity>
	--- Spawn Ball Test
	function spawnBallTest (self, Parameters: Array<BallSpawnParameters>): nil
	--- Spawn Ball
	function spawnBall (self, CanSpawnMany: bool, OverrideSpawnLocation: Vector): DiscEntity?
	--- Smooth Reset Ball Over Time
	function smoothResetBallOverTime (self, Seconds: float): nil
	--- Smooth Reset Ball
	function smoothResetBall (self): nil
	--- Set if Should Freeze Ball Upon Reset
	function setIfShouldFreezeBallUponReset (self, bShould: bool): nil
	--- Reset Ball To
	function resetBallTo (self, Position: Vector): nil
	--- Reset Ball
	function resetBall (self): nil
	--- Place Ball on Floor
	function placeBallOnFloor (self): nil
	--- Place Ball One Unit Above Floor
	function placeBallOneUnitAboveFloor (self): nil
	--- Kill Personal Ball Using Disc
	function killPersonalBallUsingDisc (self, DiscToDestroy: DiscEntity?): nil
	--- Kill Personal Ball
	function killPersonalBall (self, PlayerIndex: int32): nil
	--- Kill Ball
	function killBall (self, Index: int32): nil
	--- Gravitate Ball
	function gravitateBall (self): nil
	--- Get Up Vector Luau
	function getUpVectorLuau (self): Vector
	--- Get Spawned Ball
	function getSpawnedBall (self): DiscEntity?
	--- Get Forward Vector Luau
	function getForwardVectorLuau (self): Vector
	--- Get Actor Location Luau
	function getActorLocationLuau (self): Vector
	--- Disc Was Hit
	function discWasHit (self): nil
	--- Destroy Ball
	function destroyBall (self, Entity: DiscEntity?): nil
	--- Begin Listening for Ball Grounded
	function beginListeningForBallGrounded (self): nil
	--- Add Smooth Spin Over Time
	function addSmoothSpinOverTime (self, SpinSpeed: float, Seconds: float): nil
	--- Add Smooth Offset Over Time
	function addSmoothOffsetOverTime (self, Offset: Vector, Seconds: float): nil
	--- Add Smooth Offset from Client
	function addSmoothOffsetFromClient (self, LocalDisc: DiscEntity?, Offset: Vector): nil
	--- Add Smooth Offset
	function addSmoothOffset (self, Offset: Vector): nil
end

declare extern type BallSpawnerComponent_Class with
end
declare BallSpawnerComponent: BallSpawnerComponent_Class

--- Basic Button Component
declare extern type BasicButtonComponent extends LuauBehavior with
	bOnlyEmitEventsForGamemodePlayerInteractions: bool
	onButtonPressEvent: {
		Listen: (callback: () -> ()) -> number,
	}
	onButtonPressByGamemodePlayerEvent: {
		Listen: (callback: () -> ()) -> number,
	}
	--- On Enable Button Server
	function onEnableButtonServer (self): nil
	--- On Button Press by Gamemode Player Always
	function onButtonPressByGamemodePlayerAlways (self): nil
	--- Lua Enable Button
	function luaEnableButton (self): nil
	--- Lua Disable Button
	function luaDisableButton (self): nil
end

declare extern type BasicButtonComponent_Class with
end
declare BasicButtonComponent: BasicButtonComponent_Class

--- Course
declare extern type Course extends Actor with
	entryData: FullCourseEntryData
	courseData: FullCourseData
	--- Used to define how to prevent cheating during the quest.
	anticheatParams: A2PreventQuestCheatingParams
	--- If set above zero the course will automatically fail after TimeLimit seconds
	timeLimit: float
	warningTimeLimit: float
end

declare extern type Course_Class with
end
declare Course: Course_Class

--- Data Table Component
declare extern type DataTableComponent extends LuauBehavior with
	test3: Array<StyleOverRange>
	test2: StyleOverRange
	isInDataTransaction: bool
	--- Set Shared Styles
	function setSharedStyles (self, Styles: Array<StyleOverRange>): nil
	--- Set Row Gaps
	function setRowGaps (self, RowGaps: Array<LayoutGap>): nil
	--- Set Layout Style
	function setLayoutStyle (self, Settings: LayoutSettings): nil
	--- Set Column Gaps
	function setColumnGaps (self, ColumnGaps: Array<LayoutGap>): nil
	--- Set Cell Text Color
	function setCellTextColor (self, Text: LinearColor, Row: int32, Col: int32): nil
	--- Set Cell Text
	function setCellText (self, Text: String, Row: int32, Col: int32): nil
	--- Set Cell Background Color
	function setCellBackgroundColor (self, Text: LinearColor, Row: int32, Col: int32): nil
	--- Get Index
	function getIndex (self, Test: String): int32
	--- End Data Transaction
	function endDataTransaction (self): nil
	--- Clear Cell Text Color
	function clearCellTextColor (self, Text: LinearColor, Row: int32, Col: int32): nil
	--- Clear Cell Background Color
	function clearCellBackgroundColor (self, Text: LinearColor, Row: int32, Col: int32): nil
	--- Begin Data Transaction
	function beginDataTransaction (self): nil
end

declare extern type DataTableComponent_Class with
end
declare DataTableComponent: DataTableComponent_Class

--- Data Table Entry
declare extern type DataTableEntry extends UserWidget with
	--- Set Text
	function setText (self, Text: String): nil
end

declare extern type DataTableEntry_Class with
end
declare DataTableEntry: DataTableEntry_Class

--- Data Table Widget
declare extern type DataTableWidget extends UserWidget with
	--- Set Layout
	function setLayout (self, NewSettings: LayoutSettings): nil
	--- Set Cell Text
	function setCellText (self, Text: String, Row: int32, Col: int32): nil
	--- Is Valid Index
	function isValidIndex (self, Row: int32, Col: int32): bool
	--- Apply Text Justification
	function applyTextJustification (self, Justification: TextJustify): nil
	--- Apply Cell Style Range
	function applyCellStyleRange (self, Style: CellStyle, StartRow: int32, StartCol: int32, EndRow: int32, EndCol: int32): nil
end

declare extern type DataTableWidget_Class with
end
declare DataTableWidget: DataTableWidget_Class

--- This class implements the MovementComponent interface in order to provide custom sweeping control.
declare extern type PropMovementComponent with
	--- Effective radius of a ball/cylinder for the purposes of calculating magnus effect and spin-bounce torque.
	--- Does not affect lift from spin if bApplyMagnusEffect is false.
	effectiveRadius: float
end

declare extern type PropMovementComponent_Class with
end
declare PropMovementComponent: PropMovementComponent_Class

--- Driftball Control Panel Component
declare extern type DriftballControlPanelComponent extends LuauBehavior with
	restartButtonHit: {
		Listen: (callback: () -> ()) -> number,
	}
	practiceModeButtonHit: {
		Listen: (callback: () -> ()) -> number,
	}
end

declare extern type DriftballControlPanelComponent_Class with
end
declare DriftballControlPanelComponent: DriftballControlPanelComponent_Class

--- Event Component
declare extern type EventComponent extends LuauBehavior with
	serverEvent: {
		Listen: (callback: (integerArg: int32) -> ()) -> number,
	}
	serverEventData: {
		Listen: (callback: (arg: Ref) -> ()) -> number,
	}
	on_MulticastEventData: {
		Listen: (callback: (arg: Ref) -> ()) -> number,
	}
	eventCompleted: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	eventCompleteWithInt: {
		Listen: (callback: (integerArg: int32) -> ()) -> number,
	}
	--- Trigger Multicast Event with Data
	function triggerMulticastEventWithData (self, Ref: Ref): nil
	--- Trigger Event with Int
	function triggerEventWithInt (self, IntegerArg: int32): nil
	--- Trigger Event with Data
	function triggerEventWithData (self, Ref: Ref): nil
	--- Get Local Position
	function getLocalPosition (self): Vector
	--- Event Complete with Disc Argument
	function eventCompleteWithDiscArgument (self, Disc: DiscEntity?): nil
end

declare extern type EventComponent_Class with
end
declare EventComponent: EventComponent_Class

--- Game State Manager Component
declare extern type GameStateManagerComponent extends LuauBehavior with
	skipGameState: {
		Listen: (callback: () -> ()) -> number,
	}
	forceBallHitStartTrigger: {
		Listen: (callback: () -> ()) -> number,
	}
	matchmakingStartMatch: {
		Listen: (callback: () -> ()) -> number,
	}
	matchmakingCancelMatch: {
		Listen: (callback: () -> ()) -> number,
	}
	getArenaWalls: {
		Listen: (callback: () -> ()) -> number,
	}
	ballHitEvent: {
		Listen: (callback: (eventType: int32) -> ()) -> number,
	}
	scraprunEvent: {
		Listen: (callback: (eventType: int32) -> ()) -> number,
	}
	getScoreboards: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Update Game State
	function updateGameState (self, NewState: uint8): nil
	--- Skip Game State Timer
	function skipGameStateTimer (self): nil
	--- True when this arena is matchmaking-only (SBMM slot tag + matchmaking enabled on this
	--- server). The gamemode script must then refuse player-initiated starts (ball trigger):
	--- CallMatchmakingStartMatch is the only start path, so a match can't begin before the
	--- matchmaking subsystem says the roster is ready.
	function isSbmmStartLocked (self): bool
	--- Call Matchmaking Start Match
	function callMatchmakingStartMatch (self): nil
	--- Call Matchmaking Cancel Match
	function callMatchmakingCancelMatch (self): nil
	--- Call Ball Hits Start Trigger
	function callBallHitsStartTrigger (self): nil
end

declare extern type GameStateManagerComponent_Class with
end
declare GameStateManagerComponent: GameStateManagerComponent_Class

--- Game Time Component
declare extern type GameTimeComponent extends LuauBehavior with
	onGetGameTime: {
		Listen: (callback: (gameSeconds: double, gameMinutes: double) -> ()) -> number,
	}
	onGetSoundManager: {
		Listen: (callback: () -> ()) -> number,
	}
	onGetCountdownTime: {
		Listen: (callback: (gameSeconds: double, gameBegun: bool) -> ()) -> number,
	}
	onTimerStopped: {
		Listen: (callback: () -> ()) -> number,
	}
	onCountdownEnd: {
		Listen: (callback: () -> ()) -> number,
	}
	enterGameState: {
		Listen: (callback: (state: int32) -> ()) -> number,
	}
	--- Start Timer with Countdown
	function startTimerWithCountdown (self, ms: double): nil
	--- Start Timer
	function startTimer (self): nil
	--- Start Countdown
	function startCountdown (self, ms: double): nil
	--- Skip Timer to End
	function skipTimerToEnd (self): nil
	--- Skip Countdown
	function skipCountdown (self): nil
	--- Set the max time of the timer
	--- @param ms The Ms of the max length of the timer
	function setRoundTime (self, ms: double): nil
	--- Set Clock Bounce
	function setClockBounce (self, HasBegun: bool): nil
	--- Reset Timer
	function resetTimer (self): nil
	--- Pause Timer
	function pauseTimer (self): nil
	--- Lua Set Game Begun
	function luaSetGameBegun (self, HasBegun: bool): nil
	--- Is Countdown Running
	function isCountdownRunning (self): bool
	--- Get Ms in Game Clock
	function getMsInGameClock (self): float
	--- Get Game Time
	function getGameTime (self): Text
	--- Get Game Seconds
	function getGameSeconds (self): Text
	--- Get Game Minutes
	function getGameMinutes (self): Text
	--- Get Countdown Seconds
	function getCountdownSeconds (self): Text
	--- Get Countdown Minutes
	function getCountdownMinutes (self): Text
end

declare extern type GameTimeComponent_Class with
end
declare GameTimeComponent: GameTimeComponent_Class

--- Spectator Luau APIs for the GameTimeComponent
declare extern type SpectatorGameTimeComponent with
	--- Returns the shown time in decimal seconds
	function getTimeSeconds (self): double
	--- Returns the secondary shown time in decimal seconds
	function getSecondaryTimeSeconds (self): double
end

declare extern type SpectatorGameTimeComponent_Class with
end
declare SpectatorGameTimeComponent: SpectatorGameTimeComponent_Class

--- Goal Component
declare extern type GoalComponent extends LuauBehavior with
	blueprintOnEffectOn: {
		Listen: (callback: () -> ()) -> number,
	}
	blueprintOnEffectOff: {
		Listen: (callback: () -> ()) -> number,
	}
	setNeutralGoalieBlocks: {
		Listen: (callback: () -> ()) -> number,
	}
	playSound: {
		Listen: (callback: () -> ()) -> number,
	}
	setGoalShape: {
		Listen: (callback: (goalShape: int32) -> ()) -> number,
	}
	onGoalScored: {
		Listen: (callback: (goalInfo: GoalInfo) -> ()) -> number,
	}
	onGoalScoredWithDisc: {
		Listen: (callback: (goalInfo: GoalInfo, disc: DiscEntity) -> ()) -> number,
	}
	--- Get Position
	function getPosition (self): Vector
	--- Get Forward Vector Luau
	function getForwardVectorLuau (self): Vector
end

declare extern type GoalComponent_Class with
end
declare GoalComponent: GoalComponent_Class

--- Goalie Training Component
declare extern type GoalieTrainingComponent extends LuauBehavior with
	blueprintOnDiscSpawned: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	blueprintOnDisabled: {
		Listen: (callback: () -> ()) -> number,
	}
	blueprintOnEnabled: {
		Listen: (callback: () -> ()) -> number,
	}
	blueprintEndBecausePlayerLeft: {
		Listen: (callback: () -> ()) -> number,
	}
	spawnNextBall: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Spawn Next Ball on Server
	function spawnNextBallOnServer (self): nil
	--- Set Most Saves on Difficulty
	function setMostSavesOnDifficulty (self, Difficulty: int32, NewMostSaves: int32, PlayerName: String): nil
	--- Set Difficulty
	function setDifficulty (self, NewDifficulty: int32): nil
	--- Request Training Ball at Location
	function requestTrainingBallAtLocation (self, Location: Vector, Rotation: Vector): DiscEntity?
	--- Player Has Joined
	function playerHasJoined (self): nil
	--- Lua Enable
	function luaEnable (self): nil
	--- Lua Disable
	function luaDisable (self): nil
	--- End Because Player Left
	function endBecausePlayerLeft (self): nil
end

declare extern type GoalieTrainingComponent_Class with
end
declare GoalieTrainingComponent: GoalieTrainingComponent_Class

--- Golf Cup Component
declare extern type GolfCupComponent extends LuauBehavior with
	self: GolfCupComponent?
	onBallInCup_Server: {
		Listen: (callback: (cup: GolfCupComponent, score: int32, entity: DiscEntity) -> ()) -> number,
	}
	onBallInCup_Multicast: {
		Listen: (callback: (cup: GolfCupComponent, score: int32, entity: DiscEntity) -> ()) -> number,
	}
	--- Set Outline Visibility
	function setOutlineVisibility (self, Show: bool): nil
	--- Set Enable HUDIndicator
	function setEnableHUDIndicator (self, Enable: bool): nil
	--- Set Enable Arrow Indicator
	function setEnableArrowIndicator (self, Enable: bool): nil
	--- Set Cup Visibility
	function setCupVisibility (self, Show: bool): nil
	--- Ball in Cup
	function ballInCup (self, Score: int32, Entity: DiscEntity?): nil
end

declare extern type GolfCupComponent_Class with
end
declare GolfCupComponent: GolfCupComponent_Class

--- Golf Score Manager Component
declare extern type GolfScoreManagerComponent extends LuauBehavior with
	--- Set Par Values
	function setParValues (self, ParValues: Array<int32>): nil
	--- On Player Start Hole
	function onPlayerStartHole (self, PlayerID: int32, HoleNumber: int32): nil
	--- On Player Score Seconds
	function onPlayerScoreSeconds (self, PlayerID: int32, HoleNumber: int32, Score: float): nil
	--- On Player Score
	function onPlayerScore (self, PlayerID: int32, HoleNumber: int32, Score: int32): nil
	--- On Player Leave
	function onPlayerLeave (self, PlayerID: int32): nil
	--- On New Player
	function onNewPlayer (self, PlayerID: int32, PlayerName: String): nil
	--- Make Sure Player Exists
	function makeSurePlayerExists (self, PlayerID: int32, PlayerName: String): nil
end

declare extern type GolfScoreManagerComponent_Class with
end
declare GolfScoreManagerComponent: GolfScoreManagerComponent_Class

--- Golf Tee
declare extern type GolfTee extends Actor with
	--- Set Enable Arrow Indicator
	function setEnableArrowIndicator (self, Active: bool): nil
	cast:
		((self: GolfTee, Type: GolfTeeComponent_Class) -> GolfTeeComponent)
end

declare extern type GolfTee_Class with
end
declare GolfTee: GolfTee_Class

--- Enables an object to be grabbed. This is used for balls/"prop" objects that can be moved & thrown as well as
--- static handles/"climbables" the player can use to propel themself.
declare extern type GrabbableComponent extends SceneComponent with
	--- begin constrained movement config
	--- $$$FRK(TODO) 2025-01-20: Add component visualizers for these so they can be seen clearly in-editor
	constrainedMovement: GrabbableConstrainedMovement
	translateOneAxisParams: TranslateOneAxisParams
	translateTwoAxisParams: TranslateTwoAxisParams
	rotateOneAxisParams: RotateOneAxisParams
	rotateTwoAxisParams: RotateTwoAxisParams
	rotateFreeParams: RotateFreeParams
	rotateConeParams: RotateConeParams
end

declare extern type GrabbableComponent_Class with
end
declare GrabbableComponent: GrabbableComponent_Class

--- File I/O for camera scripts, scoped to the calling script's package folder.
declare extern type LuauFile with
end

declare extern type LuauFile_Class with
	--- Writes a text file inside the calling script's package folder.
	saveText: (Path: String, Contents: String) -> bool
	--- Writes an array of bytes (each in [0, 255]) to a file.
	saveBytes: (Path: String, Bytes: Array<uint8>) -> bool
	--- Loads and decodes an image file.
	loadTexture: (Path: String) -> LuauTexture?
	--- Reads a text file from within the calling script's package folder.
	loadText: (Path: String) -> String
	--- Reads a binary file and returns its bytes as a 1-indexed table of values in [0, 255].
	loadBytes: (Path: String) -> Array<uint8>
	--- Lists all files inside the calling script's package folder recursively.
	--- Pass "" to list the whole package, or a relative subfolder to list just that folder.
	listFiles: (Path: String) -> Array<String>
end
declare LuauFile: LuauFile_Class

--- Luau Gui
declare extern type Gui with
end

declare extern type Gui_Class with
	--- Creates a vertical integer slider.
	--- @param Label The label for the slider.
	--- @param Height The desired height of the slider.
	--- @param InputInt The current value of the slider.
	--- @param Min The minimum value of the slider.
	--- @param Max The maximum value of the slider.
	vSliderInt: (Label: String, Height: int32, InputInt: int32, Min: int32, Max: int32) -> int32
	--- Creates a vertical floating-point slider.
	--- @param Label The label for the slider.
	--- @param Height The desired height of the slider.
	--- @param InputFloat The current value of the slider.
	--- @param Min The minimum value of the slider.
	--- @param Max The maximum value of the slider.
	vSliderFloat: (Label: String, Height: int32, InputFloat: double, Min: double, Max: double) -> double
	--- Unindents the drawing cursor, moving subsequent elements to the left.
	unindent: () -> nil
	--- Pops the current tree node, ending the indented section.
	--- Must be called after TreeNode if it returned true.
	treePop: () -> nil
	--- Creates a tree node, often used for hierarchical data.
	--- @param Label The label for the tree node.
	treeNode: (Label: String) -> bool
	--- A float slider with time labels and custom stand and end times
	--- @param Label The label for the timeline.
	--- @param PlaybackTime The current playback time.
	--- @param StartTime The start time of the timeline.
	--- @param EndTime The end time of the timeline.
	--- @param SnapTimeInterval The interval for snapping playback time.
	timeline: (Label: String, PlaybackTime: float, StartTime: float, EndTime: float, SnapTimeInterval: float) -> float
	--- Displays text that wraps to the next line at the edge of the window/region.
	--- @param Text The string to display.
	textWrapped: (Text: String) -> nil
	--- Displays text using the greyed-out "disabled" color.
	--- @param Text The string to display.
	textDisabled: (Text: String) -> nil
	--- Displays text in the given color.
	--- @param Color The text color.
	--- @param Text The string to display.
	textColored: (Color: LinearColor, Text: String) -> nil
	--- Displays static text
	--- @param Text The string to display.
	text: (Text: String) -> nil
	--- Sets up the properties for the next column in a table.
	--- @param Id The ID/name of the column.
	tableSetupColumn: (Id: String) -> nil
	--- Advances to the next row in a table.
	tableNextRow: () -> nil
	--- Advances to the next column in the current table row.
	tableNextColumn: () -> bool
	--- Renders the header row for a table.
	tableHeadersRow: () -> nil
	--- Adds a small vertical space.
	spacing: () -> nil
	--- Button with (FramePadding.y == 0) to easily embed within text
	--- @param Label The text label for the button.
	smallButton: (Label: String) -> bool
	--- Creates an integer slider.
	--- @param Label The label for the slider.
	--- @param InputInt The current value of the slider.
	--- @param Min The minimum value of the slider.
	--- @param Max The maximum value of the slider.
	sliderInt: (Label: String, InputInt: int32, Min: int32, Max: int32) -> int32
	--- Creates a slider for a 4-component vector (e.g., Quaternion).
	--- @param Label The label for the slider.
	--- @param Input The current FQuat value.
	--- @param Min The minimum value for each component.
	--- @param Max The maximum value for each component.
	sliderFloat4: (Label: String, Input: Quat, Min: double, Max: double) -> Quat
	--- Creates a slider for a 3D vector.
	--- @param Label The label for the slider.
	--- @param Input The current FVector value.
	--- @param Min The minimum value for each component.
	--- @param Max The maximum value for each component.
	sliderFloat3: (Label: String, Input: Vector, Min: double, Max: double) -> Vector
	--- Creates a slider for a 2D vector.
	--- @param Label The label for the slider.
	--- @param Input The current FVector2D value.
	--- @param Min The minimum value for each component.
	--- @param Max The maximum value for each component.
	sliderFloat2: (Label: String, Input: Vector2, Min: float, Max: float) -> Vector2
	--- Creates a floating-point slider.
	--- @param Label The label for the slider.
	--- @param InputFloat The current value of the slider.
	--- @param Min The minimum value of the slider.
	--- @param Max The maximum value of the slider.
	sliderFloat: (Label: String, InputFloat: double, Min: double, Max: double) -> double
	--- Sets the width of the next widget, in pixels. Negative values align the widget's right edge
	--- that many pixels from the right of the window (-1 spans the available width).
	--- @param Width The width in pixels.
	setNextItemWidth: (Width: double) -> nil
	--- Sets a simple tooltip for the last rendered item.
	--- @param Text The text to display in the tooltip.
	setItemTooltip: (Text: String) -> nil
	--- Sets the last rendered item to be the default focus when its window is first opened.
	setItemDefaultFocus: () -> nil
	--- Displays a text label centered within a horizontal separator line.
	--- @param Text The string to display as a separator text.
	separatorText: (Text: String) -> nil
	--- Draws a horizontal line to visually separate GUI elements.
	separator: () -> nil
	--- Creates a selectable item, often used within combo boxes or lists.
	--- @param Label The label for the selectable item.
	--- @param bIsSelected True if the item is currently selected.
	selectable: (Label: String, bIsSelected: bool) -> bool
	--- Call between widgets or groups to layout them horizontally.
	sameLine: () -> nil
	--- Creates a slider that allows selecting a range (min and max) within a given overall range.
	--- @param Label The label for the range slider.
	--- @param SelectedRange A FVector2D where X is the selected min and Y is the selected max.
	--- @param Min The overall minimum value.
	--- @param Max The overall maximum value.
	--- @param Clamp Clamp start and end of range to stay within the slider
	rangeSlider: (Label: String, SelectedRange: Vector2, Min: float, Max: float, Clamp: bool) -> Vector2
	--- Pushes a unique ID onto the ID stack. Essential for widgets with same labels in loops.
	--- @param Id The ID to push (can be a string or integer).
	pushId: (Id: String) -> nil
	--- Pops an ID from the ID stack. Must be called after PushId.
	popId: () -> nil
	--- Inserts a vertical space.
	newLine: () -> nil
	--- Returns the indices of the currently selected keyframes in a keyframe row.
	--- @param Label The label of the keyframe row to query.
	keyframeRowSelectedKeyframes: (Label: String) -> Array<int32>
	--- Returns true if a keyframe row is currently being dragged.
	--- @param Label The label of the keyframe row to check.
	keyframeRowIsDragging: (Label: String) -> bool
	--- A horizontal row with points that hold a position and value
	--- @param Label The label for the keyframe row.
	--- @param Vectors An array of FVector2D representing the keyframe points (X=time, Y=value).
	--- @param PlaybackTime The current playback time.
	--- @param StartTime The start time of the timeline.
	--- @param EndTime The end time of the timeline.
	--- @param SnapTimeInterval The interval for snapping keyframes.
	keyframeRow: (Label: String, Vectors: Array<Vector2>, PlaybackTime: float, StartTime: float, EndTime: float, SnapTimeInterval: float) -> Array<Vector2>
	--- Returns true if the last rendered item is hovered by the mouse.
	isItemHovered: () -> bool
	--- Returns true on the frame an item is deactivated (e.g., mouse button released).
	isItemDeactivated: () -> bool
	--- Returns true if the last rendered item is currently active (e.g., being dragged).
	isItemActive: () -> bool
	--- Returns true on the frame an item is activated (e.g., mouse button pressed down).
	isItemActivated: () -> bool
	--- Creates a text input field.
	--- @param Label The label for the input field.
	--- @param InputText The current text in the input field.
	inputText: (Label: String, InputText: String) -> String
	--- Indents the drawing cursor, pushing subsequent elements to the right.
	indent: () -> nil
	--- A bezier spline editor
	--- @param Label The label for the graph editor.
	--- @param Vectors An array of FVector2D representing the graph points.
	--- @param PlaybackTime The current playback time.
	--- @param StartTime The start time of the graph.
	--- @param EndTime The end time of the graph.
	--- @param SnapTimeInterval The interval for snapping points.
	graphEditor: (Label: String, Vectors: Array<Vector2>, PlaybackTime: float, StartTime: float, EndTime: float, SnapTimeInterval: float) -> Array<Vector2>
	--- Ends a vertical layout group. (Likely a custom ImGui extension).
	endVertical: () -> nil
	--- Ends a tooltip window. Must be called if BeginTooltip was called.
	endTooltip: () -> nil
	--- Ends a table. Must be called if BeginTable returned true.
	endTable: () -> nil
	--- Ends a tab item. Must be called only if BeginTabItem returned true.
	endTabItem: () -> nil
	--- Ends a tab bar. Must be called only if BeginTabBar returned true.
	endTabBar: () -> nil
	--- Ends a list box. Must be called if BeginListBox returned true.
	endListBox: () -> nil
	--- Ends a horizontal layout group. (Likely a custom ImGui extension).
	endHorizontal: () -> nil
	--- Ends a layout group.
	endGroup: () -> nil
	--- Ends a disabled block.
	endDisabled: () -> nil
	--- Ends a combo box. Must be called if BeginCombo returned true.
	endCombo: () -> nil
	--- Ends a child region. Must always be called after BeginChild, even if it returned false.
	endChild: () -> nil
	--- Creates a draggable integer input field.
	--- @param Label The label for the drag widget.
	--- @param Input The current integer value.
	--- @param DragSpeed The speed multiplier for dragging.
	--- @param Min The minimum value.
	--- @param Max The maximum value.
	dragInt: (Label: String, Input: int32, DragSpeed: double, Min: int32, Max: int32) -> int32
	--- Creates a draggable input for a 4-component vector (e.g., Quaternion).
	--- @param Label The label for the drag widget.
	--- @param Input The current FQuat value.
	--- @param DragSpeed The speed multiplier for dragging.
	--- @param Min The minimum value for each component.
	--- @param Max The maximum value for each component.
	dragFloat4: (Label: String, Input: Quat, DragSpeed: double, Min: double, Max: double) -> Quat
	--- Creates a draggable input for a 3D vector.
	--- @param Label The label for the drag widget.
	--- @param Input The current FVector value.
	--- @param DragSpeed The speed multiplier for dragging.
	--- @param Min The minimum value for each component.
	--- @param Max The maximum value for each component.
	dragFloat3: (Label: String, Input: Vector, DragSpeed: double, Min: double, Max: double) -> Vector
	--- Creates a draggable input for a 2D vector.
	--- @param Label The label for the drag widget.
	--- @param Input The current FVector2D value.
	--- @param DragSpeed The speed multiplier for dragging.
	--- @param Min The minimum value for each component.
	--- @param Max The maximum value for each component.
	dragFloat2: (Label: String, Input: Vector2, DragSpeed: double, Min: double, Max: double) -> Vector2
	--- Creates a draggable floating-point input field.
	--- @param Label The label for the drag widget.
	--- @param InputFloat The current float value.
	--- @param DragSpeed The speed multiplier for dragging.
	--- @param Min The minimum value.
	--- @param Max The maximum value.
	dragFloat: (Label: String, InputFloat: double, DragSpeed: double, Min: double, Max: double) -> double
	--- Creates a full, always-expanded color picker.
	--- @param Label The label for the widget.
	--- @param Input The current color.
	colorPicker: (Label: String, Input: LinearColor) -> LinearColor
	--- Creates a compact color swatch with RGBA fields. Clicking the swatch opens a color picker popup.
	--- @param Label The label for the widget.
	--- @param Input The current color.
	colorEdit: (Label: String, Input: LinearColor) -> LinearColor
	--- If returning 'true' the header is open. Doesn't indent nor push on ID stack. User doesn't have to call TreePop().
	--- @param Label The label for the header.
	collapsingHeader: (Label: String) -> bool
	--- Creates a checkbox.
	--- @param Label The label for the checkbox.
	--- @param InputBool The current boolean state of the checkbox.
	checkbox: (Label: String, InputBool: bool) -> bool
	--- Creates a button drawn in the given color.
	--- @param Color The button's background color.
	--- @param Label The text label for the button.
	buttonColored: (Color: LinearColor, Label: String) -> bool
	--- Creates a button.
	--- @param Label The text label for the button.
	button: (Label: String) -> bool
	--- Displays text prefixed with a bullet point.
	--- @param Text The string to display.
	bulletText: (Text: String) -> nil
	--- Starts a vertical layout group. (Likely a custom ImGui extension).
	--- @param Id A unique ID for the vertical group.
	beginVertical: (Id: String) -> nil
	--- Begins a tooltip window. Must be called after the item you want to attach the tooltip to.
	beginTooltip: () -> nil
	--- Begins a table.
	--- @param Id A unique ID for the table.
	--- @param ColumnsCount The number of columns in the table.
	beginTable: (Id: String, ColumnsCount: int32) -> bool
	--- Begins a tab item within a tab bar.
	--- @param Label The label shown on the tab.
	beginTabItem: (Label: String) -> bool
	--- Begins a tab bar. Tab items created between this and EndTabBar appear as tabs.
	--- @param Id A unique ID for the tab bar.
	beginTabBar: (Id: String) -> bool
	--- Begins a scrollable list box.
	--- @param Id A unique ID for the list box.
	beginListBox: (Id: String) -> bool
	--- Starts a horizontal layout group. (Likely a custom ImGui extension).
	--- @param Id A unique ID for the horizontal group.
	beginHorizontal: (Id: String) -> nil
	--- Begins a layout group. Widgets between this and EndGroup are treated as a single item for
	--- layout (e.g. SameLine) and bounding-box purposes.
	beginGroup: () -> nil
	--- Starts a disabled block. All subsequent widgets will be grayed out and non-interactive.
	beginDisabled: () -> nil
	--- Starts a combo box.
	--- @param Label The label for the combo box.
	--- @param PreviewValue The text displayed when the combo box is closed.
	beginCombo: (Label: String, PreviewValue: String) -> bool
	--- Begins a scrollable/clipped child region inside the current window. This is NOT a separate
	--- window. A size component of 0 fills the available space on that axis.
	--- @param Id A unique ID for the child region.
	--- @param Width The width of the region (0 = fill available width).
	--- @param Height The height of the region (0 = fill available height).
	--- @param Border Whether to draw a border around the region.
	beginChild: (Id: String, Width: double, Height: double, Border: bool) -> bool
end
declare Gui: Gui_Class

--- JSON parsing and serialization for camera scripts.
declare extern type LuauJson with
end

declare extern type LuauJson_Class with
	--- Serializes a table (object or array) to a JSON string. Values may be tables,
	--- numbers, strings or booleans; anything else makes the whole stringify fail
	--- and return an empty string.
	--- @param Pretty Multi-line indented output instead of condensed.
	stringify: (Value: Ref, Pretty: bool) -> String
	--- Parses a JSON string. Objects and arrays become tables, null becomes nil.
	--- Returns nil if the text is not valid JSON.
	parse: (Text: String) -> Ref
end
declare LuauJson: LuauJson_Class

--- Luau Mesh
declare extern type LuauMesh extends Actor with
	vertices: Array<Vector>
	triangles: Array<int32>
	normals: Array<Vector>
	uVs: Array<Vector2>
	--- Optional. When nil the mesh renders solid `color` instead
	texture: LuauTexture?
	--- Solid color the mesh renders with when no texture is set (white by default).
	color: LinearColor
	--- Optional normal map. Forced to linear (non-sRGB) sampling on draw.
	normalTexture: LuauTexture?
	position: Vector
	rotation: Quat
	scale: Vector
	--- Set Scale
	function setScale (self, Value: Vector): nil
	--- Set Rotation
	function setRotation (self, Value: Quat): nil
	--- Set Position
	function setPosition (self, Value: Vector): nil
	--- Get Scale
	function getScale (self): Vector
	--- Get Rotation
	function getRotation (self): Quat
	--- Get Position
	function getPosition (self): Vector
	--- Draw
	function draw (self): nil
	--- Destroy and Remove
	function destroy (self): nil
end

declare extern type LuauMesh_Class with
end
declare LuauMesh: LuauMesh_Class

--- Spawns a dynamic point light in the world. This is intended for use in Luau camera scripts
declare extern type LuauPointLight extends Actor with
	--- UFUNCTION(LuauCallable)
	--- static ALuauPointLight* New();
	--- static ULuauPointLight* New(FVector Position, float Intensity, FVector Color);
	position: Vector
	--- The brightness of the light
	intensity: float
	--- The RGB color of the light, values are from 0-1
	color: Vector
	--- The range of the light in world units. This is the distance at which the light's intensity will be reduced to 0.
	radius: float
	--- Set Position
	function setPosition (self, Value: Vector): nil
	--- Set Intensity
	function setIntensity (self, Value: float): nil
	--- Set Color
	function setColor (self, Value: Vector): nil
	--- Set Attenuation Radius
	function setAttenuationRadius (self, Value: float): nil
	--- Get Position
	function getPosition (self): Vector
	--- Get Intensity
	function getIntensity (self): float
	--- Get Color
	function getColor (self): Vector
	--- Get Attenuation Radius
	function getAttenuationRadius (self): float
	--- Destroy and Remove
	function destroy (self): nil
end

declare extern type LuauPointLight_Class with
end
declare LuauPointLight: LuauPointLight_Class

--- Luau Texture
declare extern type LuauTexture with
end

declare extern type LuauTexture_Class with
	--- Decodes PNG / JPG / BMP into a texture.
	--- Returns nil on failure.
	fromBytes: (Bytes: Array<uint8>) -> LuauTexture?
end
declare LuauTexture: LuauTexture_Class

--- Module State Spectator Lua Api
declare extern type ModuleStateSpectatorLuaApi with
	--- This actual value is never used, only as a proxy for allowing the getter to work
	transform: Transform
	--- Get Transform
	function getTransform (self): Transform
	--- Gets the current score for the specified team
	--- @param TeamIndex Which team to get the score for. 0-indexed.
	function getTeamScore (self, TeamIndex: int32): float
	--- Gets the number of round wins for the specified team
	--- @param TeamIndex Which team to get the score for. 0-indexed.
	function getTeamRoundsWon (self, TeamIndex: int32): float
	--- Get Team Colors Array
	function getTeamColorsArray (self): Array<TeamColor>
	--- Get String Config Variable
	function getStringConfigVariable (self, VariableName: String): String
	--- Get Slot Id
	function getSlotId (self): String
	--- Get Number Config Variable
	function getNumberConfigVariable (self, VariableName: String): float
	--- Get Is Game Running
	function getIsGameRunning (self): bool
	--- Returns an object that contains game time information
	function getGameTimeComponent (self): SpectatorGameTimeComponent?
	--- Get Bool Config Variable
	function getBoolConfigVariable (self, VariableName: String): bool
end

declare extern type ModuleStateSpectatorLuaApi_Class with
end
declare ModuleStateSpectatorLuaApi: ModuleStateSpectatorLuaApi_Class

--- Movable Component
declare extern type MovableComponent with
	bMuteSounds: bool
	onRotationReachedTarget: {
		Listen: (callback: () -> ()) -> number,
	}
	onRotationReachedDegreesLimit: {
		Listen: (callback: () -> ()) -> number,
	}
	onTranslationReachedTarget: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Sets the translation target in world space.
	function setTranslationTarget (self, NewTarget: Vector): nil
	--- Sets the translation speed.
	function setTranslationSpeed (self, NewSpeed: float): nil
	--- Sets the rotation target. This is susceptible to errors regarding
	---        * quaternion slerp. For example, setting a rotation target of
	---        * your current rotation + 180 degrees is not deterministic in terms of which
	---        * direction your rotation will occur. It can also introduce errors in terms of networking,
	---        * where the server will rotate one direction but the client will rotate another.
	---        * If you use SetRotationTarget, I suggest to only use rotations of 179 degrees.
	---        * Otherwise, use SetRotationAxisDegreesOfRotation and SetRotationAxis.
	function setRotationTarget (self, NewTarget: Quat): nil
	--- Sets the speed of rotation.
	function setRotationSpeed (self, NewSpeed: float): nil
	--- Sets the pivot point in local space. Same as SetPivotPoint.
	function setRotationPivotPoint (self, Pivot: Vector): nil
	--- Sets a limit on how many degrees the movable will rotate on it's axis.
	---        * A value of 0 means no limit.
	---        * Every time the rotation data changes, the movable assumes that it has not rotated at all.
	---        * For example, if you set the limit to 180, rotate it 90 degrees, then change it's rotation axis,
	---        * it will rotate for another 180 degrees before stopping.
	function setRotationAxisDegreesOfRotation (self, NewDegreesOfRotation: float): nil
	--- Sets the rotation axis in world space.
	function setRotationAxis (self, Axis: Vector): nil
	--- Sets the pivot point in local space. Same as SetRotationPivotPoint.
	function setPivotPoint (self, Pivot: Vector): nil
	--- Sets if the movable is actively translating.
	function setIsTranslating (self, bNewIsTranslating: bool): nil
	--- Sets if the movable is rotating to a target.
	function setIsRotatingToTarget (self, bNewIsRotatingToTarget: bool): nil
	--- Sets if the movable is actively rotating on it's axis.
	function setIsRotatingOnAxis (self, bNewIsRotatingOnAxis: bool): nil
	--- Gets the translation target in world space.
	function getTranslationTarget (self): Vector
	--- Gets the translation speed.
	function getTranslationSpeed (self): float
	--- Gets the rotation target.
	function getRotationTarget (self): Quat
	--- Gets the speed of rotation.
	function getRotationSpeed (self): float
	--- Gets the rotation axis.
	function getRotationAxis (self): Vector
	--- Gets the location of the pivot point in world space. Same as GetCurrentLocation.
	function getPivotPointInWorldSpace (self): Vector
	--- Gets if the movable is actively translating.
	function getIsTranslating (self): bool
	--- Gets if the movable is rotating to a target.
	function getIsRotatingToTarget (self): bool
	--- Gets if the movable is rotating on it's axis.
	function getIsRotatingOnAxis (self): bool
	--- Gets the up vector of the movable.
	function getCurrentUpVector (self): Vector
	--- Gets the current quaternion of the movable.
	function getCurrentRotation (self): Quat
	--- Gets the right vector of the movable.
	function getCurrentRightVector (self): Vector
	--- Gets the current location of the movable in world space. Same as GetPivotPointInWorldSpace.
	function getCurrentLocation (self): Vector
	--- Gets the forward vector of the movable.
	function getCurrentForwardVector (self): Vector
	--- Get Bounds Sphere Radius
	function getBoundsSphereRadius (self): double
	--- Get Bounds Center
	function getBoundsCenter (self): Vector
	--- Gets the quaternion of the movable when it was spawned.
	function getBeginPlayQuat (self): Quat
	--- Gets the location of the movable when it was spawned.
	function getBeginPlayLocation (self): Vector
end

declare extern type MovableComponent_Class with
end
declare MovableComponent: MovableComponent_Class

--- Physical Component
declare extern type PhysicalComponent extends LuauBehavior with
	onHitByDisc: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	onHitByPlayer: {
		Listen: (callback: (playerIndex: int32) -> ()) -> number,
	}
	onHitByPlayerServer: {
		Listen: (callback: (playerIndex: int32) -> ()) -> number,
	}
	onOverlapByDisc: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	onOverlapByPlayer: {
		Listen: (callback: (playerIndex: int32) -> ()) -> number,
	}
	onOverlapEndByPlayer: {
		Listen: (callback: (playerIndex: int32) -> ()) -> number,
	}
	onOverlapByDiscSimple: {
		Listen: (callback: () -> ()) -> number,
	}
	onOverlapEndByDiscSimple: {
		Listen: (callback: () -> ()) -> number,
	}
	onOverlapEndByDisc: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	onTwoWayOverlapByDisc: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	onOverlapByPlayerSimple: {
		Listen: (callback: () -> ()) -> number,
	}
	onOverlapByPlayerClientside: {
		Listen: (callback: () -> ()) -> number,
	}
	onOverlapEndByPlayerClientside: {
		Listen: (callback: () -> ()) -> number,
	}
	onOverlapEndByPlayerSimple: {
		Listen: (callback: () -> ()) -> number,
	}
	onOverlapByPlayerServer: {
		Listen: (callback: (playerIndex: int32) -> ()) -> number,
	}
	onOverlapEndByPlayerServer: {
		Listen: (callback: (playerIndex: int32) -> ()) -> number,
	}
	onTotalPlayersOverlappingChangedOnServer: {
		Listen: (callback: (totalPlayers: int32) -> ()) -> number,
	}
	--- Show Lua Clientside
	function showLuaClientside (self): nil
	--- Tooltips
	function showLua (self): nil
	--- Setting this location will not be replicated by default.
	--- A kind of "pseudo-replication" is possible by setting the rotation using
	--- Gamemode:getTimeSeconds on the server
	--- and VRPawn.getServerWorldTime on clients.
	function setWorldRotation (self, NewQuat: Quat): nil
	--- Setting this location will not be replicated by default.
	--- A kind of "pseudo-replication" is possible by setting the position using
	--- Gamemode:getTimeSeconds on the server
	--- and VRPawn.getServerWorldTime on clients.
	function setWorldPosition (self, NewLocation: Vector): nil
	--- Set Trigger Collision
	function setTriggerCollision (self): nil
	--- Set Default Collision
	function setDefaultCollision (self): nil
	--- Collision Profiles that exist as of 1/5/2026
	--- NoCollision
	--- BlockAll
	--- IgnoreOnlyPawn
	--- OverlapOnlyPawn
	--- InvisibleWall
	--- InvisibleWallDynamic (climbable)
	--- Trigger
	--- BlockEverythingButPlayer
	--- OverlapOnlyPlayer
	--- OverlapOnlyProp
	--- WorldDynamicIgnoreAll (climbable)
	--- BlockOnlyPlayer
	--- BlockOnlyProp
	--- OverlapOnlyPawnAndProp
	function setCollisionProfileByName (self, ProfileName: String): nil
	--- Hide Lua Clientside
	function hideLuaClientside (self): nil
	--- Hide Lua
	function hideLua (self): nil
	--- Get World Position
	function getWorldPosition (self): Vector
	--- Get Pawns Overlapping on Server
	function getPawnsOverlappingOnServer (self): Array<VRPawn>
	--- Get Local Position
	function getLocalPosition (self): Vector
	--- Disable Collision Lua
	function disableCollisionLua (self): nil
end

declare extern type PhysicalComponent_Class with
end
declare PhysicalComponent: PhysicalComponent_Class

--- Post Process Settings Proxy
declare extern type PostProcessSettingsProxy with
	--- Multiplier for all bloom contributions >=0: off, 1(default), >1 brighter
	bloomIntensity: float
	--- Minimum brightness the bloom starts having effect. -1:all pixels affect bloom equally (physically correct, faster as a threshold pass is omitted), 0:all pixels affect bloom brights more, 1(default), >1 brighter
	bloomThreshold: float
	--- Defines the opening of the camera lens, Aperture is 1/fstop, typical lenses go down to f/1.2 (large opening), larger numbers reduce the DOF effect
	depthOfFieldFstop: float
	--- Distance in which the Depth of Field effect should be sharp, in unreal units (cm)
	depthOfFieldFocalDistance: float
	--- Width of the camera sensor to assume, in mm
	depthOfFieldSensorWidth: float
	--- In percent, chromatic aberration / color fringe (camera imperfection) to simulate an artifact that happens in real-world lens, mostly visible in the image corners
	chromaticAberrationIntensity: float
	--- Strength of motion blur, 0:off
	motionBlurAmount: float
	--- 0-1, 0=off/no vignette, 1=strong vignette
	vignetteIntensity: float
	--- Logarithmic adjustment for the exposure. 0: no adjustment, -1:2x darker, -2:4x darker, 1:2x brighter, 2:4x brighter, ...
	autoExposureBias: float
	--- Set Vignette Intensity
	function setVignetteIntensity (self, Value: float): nil
	--- Set Motion Blur Amount
	function setMotionBlurAmount (self, Value: float): nil
	--- Set Depth Of Field Sensor Width
	function setDepthOfFieldSensorWidth (self, Value: float): nil
	--- Set Depth Of Field Fstop
	function setDepthOfFieldFstop (self, Value: float): nil
	--- Set Depth Of Field Focal Distance
	function setDepthOfFieldFocalDistance (self, Value: float): nil
	--- Set Chromatic Aberration Intensity
	function setChromaticAberrationIntensity (self, Value: float): nil
	--- Set Bloom Threshold
	function setBloomThreshold (self, Value: float): nil
	--- Set Bloom Intensity
	function setBloomIntensity (self, Value: float): nil
	--- Set Auto Exposure Bias
	function setAutoExposureBias (self, Value: float): nil
	--- Save the current post processing settings so they persist across sessions
	function save (self): nil
	--- Reset post processing to its initial state. Does not save
	function reset (self): nil
	--- Reapply the saved post processing settings
	function load (self): nil
	--- Get Vignette Intensity
	function getVignetteIntensity (self): float
	--- Get Motion Blur Amount
	function getMotionBlurAmount (self): float
	--- Get Depth Of Field Sensor Width
	function getDepthOfFieldSensorWidth (self): float
	--- Get Depth Of Field Fstop
	function getDepthOfFieldFstop (self): float
	--- Get Depth Of Field Focal Distance
	function getDepthOfFieldFocalDistance (self): float
	--- Get Chromatic Aberration Intensity
	function getChromaticAberrationIntensity (self): float
	--- Get Bloom Threshold
	function getBloomThreshold (self): float
	--- Get Bloom Intensity
	function getBloomIntensity (self): float
	--- Get Auto Exposure Bias
	function getAutoExposureBias (self): float
end

declare extern type PostProcessSettingsProxy_Class with
end
declare PostProcessSettingsProxy: PostProcessSettingsProxy_Class

--- A loaded or recording replay
declare extern type ReplayBuffer with
	--- Should the time of this replay file automatically advance?
	isPlaying: bool
	--- When false, this replay is not rendered in the world
	visible: bool
	--- Set Playing
	function setPlaying (self, bPlaying: bool): nil
	--- Set Playback Time Seconds
	function setPlaybackTimeSeconds (self, TimeInSeconds: float): nil
	--- Saves a segment of the replay to a new file. This also re-encodes the replay with the newest replay file version.
	--- @param FileName The name of the file to save. This file will be saved in the Clips folder, and the .a2replay extension will be appended if not included.
	--- @param SegmentStartTimeSeconds The time to start the segment at. This will be rounded to the nearest frame, so it doesn't have to be exact. If StartTime is before the start of the replay, it will start at the beginning of the replay.
	--- @param SegmentEndTimeSeconds The time to end the segment at. This will be rounded to the nearest frame, so it doesn't have to be exact. If EndTime is after the end of the replay, it will end at the end of the replay.
	function saveSegmentToFile (self, FileName: String, SegmentStartTimeSeconds: float, SegmentEndTimeSeconds: float): bool
	--- Luau Set Playback Timestamp
	function setPlaybackTimestamp (self, Time: DateTime): nil
	--- The timestamp of the first frame in the replay
	function getStartTime (self): DateTime
	--- Get Playback Timestamp
	function getPlaybackTimestamp (self): DateTime
	--- Get Playback Time Seconds
	function getPlaybackTimeSeconds (self): float
	--- Get Frame at Timestamp Copy
	function getFrameAtTimestamp (self, Time: DateTime, bInterpolate: bool): ReplayFrame
	--- Get Frame at Time Seconds Copy
	function getFrameAtTimeSeconds (self, TimeInSeconds: float, bInterpolate: bool): ReplayFrame
	--- Summary info from the file header (map, players, duration); default if the file has none
	function getFileMetadata (self): ReplayFileMetadata
	--- The timestamp of the last frame in the replay
	function getEndTime (self): DateTime
	--- The duration of the replay in seconds
	function getDurationSeconds (self): float
	--- Gets the ReplayFrame at the current playback time. Setting interpolate to false will only return frames that are in the original data
	function getCurrentFrame (self, bInterpolate: bool): ReplayFrame
end

declare extern type ReplayBuffer_Class with
end
declare ReplayBuffer: ReplayBuffer_Class

--- Score Component
declare extern type ScoreComponent extends LuauBehavior with
	--- Set Team Points
	function setTeamPoints (self, TeamIndex: int32, Points: int32): nil
	--- Reset Score
	function resetScore (self): nil
	--- Red Test
	function redTest (self): nil
	--- Blueprint functions
	function incrementScoresTest (self, GoalInfo: Array<GoalInfo>): nil
	--- Increment Score Red
	function incrementScoreRed (self): nil
	--- Increment Score Blue
	function incrementScoreBlue (self): nil
	--- Blueprint functions
	function incrementScore (self, GoalInfo: GoalInfo): nil
	--- Blue print callable functions
	function getTeamPoints (self, TeamIndex: int32): int32
	--- Decrement Score Red
	function decrementScoreRed (self): nil
	--- Decrement Score Blue
	function decrementScoreBlue (self): nil
	--- Blue Test
	function blueTest (self): nil
end

declare extern type ScoreComponent_Class with
end
declare ScoreComponent: ScoreComponent_Class

--- Scraprun Actor
declare extern type ScraprunActor extends Actor with
	--- Toggle Actor Fading
	function toggleActorFading (self, bNewFading: bool): nil
	cast:
		((self: ScraprunActor, Type: MovingMeshTest_Class) -> MovingMeshTest)
		& ((self: ScraprunActor, Type: BP_ScraprunKillerArea_C_Class) -> BP_ScraprunKillerArea_C)
		& ((self: ScraprunActor, Type: BP_ScraprunEndTrap_C_Class) -> BP_ScraprunEndTrap_C)
		& ((self: ScraprunActor, Type: Trap_GrabPillarPoles_Class) -> Trap_GrabPillarPoles)
		& ((self: ScraprunActor, Type: steppingStonetrap_Class) -> steppingStonetrap)
		& ((self: ScraprunActor, Type: BP_ScrapRun_RCBallMaze_Class) -> BP_ScrapRun_RCBallMaze)
		& ((self: ScraprunActor, Type: bp_scraprun_cornertrap_twopaths1_Class) -> bp_scraprun_cornertrap_twopaths1)
		& ((self: ScraprunActor, Type: BP_scrapRun_cornerTrap_monkeyBars1_Class) -> BP_scrapRun_cornerTrap_monkeyBars1)
		& ((self: ScraprunActor, Type: BP_scraprun_cornertrap_fork1_Class) -> BP_scraprun_cornertrap_fork1)
		& ((self: ScraprunActor, Type: CornerTrap_EasyColumns_Class) -> CornerTrap_EasyColumns)
		& ((self: ScraprunActor, Type: BP_scrapRun_cornerTraps_platforms1_Class) -> BP_scrapRun_cornerTraps_platforms1)
		& ((self: ScraprunActor, Type: BP_scrapRun_cornerTraps_curvedPath1_Class) -> BP_scrapRun_cornerTraps_curvedPath1)
		& ((self: ScraprunActor, Type: BP_scraprun_cornertraps_asteroids1_Class) -> BP_scraprun_cornertraps_asteroids1)
		& ((self: ScraprunActor, Type: floatingPlatform1_Class) -> floatingPlatform1)
		& ((self: ScraprunActor, Type: TrapDoor_Class) -> TrapDoor)
		& ((self: ScraprunActor, Type: TrapSpinnerComponent_Class) -> TrapSpinnerComponent)
		& ((self: ScraprunActor, Type: TrapRotatingPlatformComponent_Class) -> TrapRotatingPlatformComponent)
		& ((self: ScraprunActor, Type: TrapFallingBlock_Class) -> TrapFallingBlock)
		& ((self: ScraprunActor, Type: SlidingPlatformComponent_Class) -> SlidingPlatformComponent)
end

declare extern type ScraprunActor_Class with
end
declare ScraprunActor: ScraprunActor_Class

--- Scraprun Stats Tracker
declare extern type ScraprunStatsTracker extends Actor with
	--- Start Tracking Match Stats
	function startTrackingMatchStats (self): nil
	--- Reset Stats Tracking
	function resetStatsTracking (self): nil
	--- Player Opened Checkpoint
	function playerOpenedCheckpoint (self, CheckpointIndex: int32, PlayerIndex: int32): nil
	--- Get Scrapper Team
	function getScrapperTeam (self): Array<int32>
	--- Get Runner Team
	function getRunnerTeam (self): Array<int32>
	--- Finalize Stats
	function finalizeStats (self, WinningTeam: int32, TrapsRemaining: int32): ScraprunStats
	--- Add Winning Runner
	function addWinningRunner (self, PlayerIndex: int32): nil
	cast:
		((self: ScraprunStatsTracker, Type: BP_ScraprunStatsTracker_Class) -> BP_ScraprunStatsTracker)
end

declare extern type ScraprunStatsTracker_Class with
end
declare ScraprunStatsTracker: ScraprunStatsTracker_Class

--- Scraprun Trap Descriptor
declare extern type ScraprunTrapDescriptor extends Actor with
	trapName: String
	trapLifetime: float
	--- Objects that should not break automatically when the trap does
	customBreakObjects: Array<A2Object>
	trapSetActive: {
		Listen: (callback: () -> ()) -> number,
	}
	trapBreak: {
		Listen: (callback: () -> ()) -> number,
	}
	onTrapFullyBroken: {
		Listen: (callback: () -> ()) -> number,
	}
	trapReset: {
		Listen: (callback: () -> ()) -> number,
	}
	playerCountChanged: {
		Listen: (callback: (numRunners: int32, numScrappers: int32) -> ()) -> number,
	}
	onConfigChanged: {
		Listen: (callback: () -> ()) -> number,
	}
	onGamemodeRunningChanged: {
		Listen: (callback: (bRunning: bool) -> ()) -> number,
	}
	--- Functions called by the main scraprun module that control the trap
	function setTrapActive (self): nil
	--- Reset Trap
	function resetTrap (self): nil
	--- Functions that can be called by the trap to inform the main scraprun module of an action
	function requestStartGame (self): nil
	--- Request Open Checkpoint
	function requestOpenCheckpoint (self, PlayerIndex: int32): nil
	--- Notify Player Count Changed
	function notifyPlayerCountChanged (self, NumRunners: int32, NumScrappers: int32): nil
	--- Notify Main Gamemode Running Changed
	function notifyMainGamemodeRunningChanged (self, bRunning: bool): nil
	--- Notify Config Changed
	function notifyConfigChanged (self): nil
	--- Mark Player Has Won
	function markPlayerHasWon (self, PlayerIndex: int32): nil
	--- Functions that can be called by the trap to get information needed for the trap to function
	function hasCheckpoint (self): bool
	--- Get Trap Bundle Name
	function getTrapBundleName (self): String
	--- Get String Config Variable
	function getStringConfigVariable (self, StringName: String): String
	--- Get Number Config Variable
	function getNumberConfigVariable (self, NumberName: String): float
	--- Get Bool Config Variable
	function getBoolConfigVariable (self, BooleanName: String): bool
	--- Break Trap
	function breakTrap (self): nil
	cast:
		((self: ScraprunTrapDescriptor, Type: BP_ScraprunTrapDescriptor_Class) -> BP_ScraprunTrapDescriptor)
end

declare extern type ScraprunTrapDescriptor_Class with
end
declare ScraprunTrapDescriptor: ScraprunTrapDescriptor_Class

--- ScraprunTrapInterface -> acts as an interface to a ScraprunTrapManager from within a game mode
--- (since the trap manager must be placed in UE)
declare extern type ScraprunTrapInterface extends Actor with
	numTrapsChanged: {
		Listen: (callback: () -> ()) -> number,
	}
	onTrapBundleLoaded: {
		Listen: (callback: (name: String) -> ()) -> number,
	}
	trapStartGame: {
		Listen: (callback: () -> ()) -> number,
	}
	trapOpenCheckpoint: {
		Listen: (callback: (checkpointIndex: int32, playerIndex: int32) -> ()) -> number,
	}
	playerHasWon: {
		Listen: (callback: (value: int32) -> ()) -> number,
	}
	--- Notify Player Count Changed
	function notifyPlayerCountChanged (self, NumRunners: int32, NumScrappers: int32): nil
	--- Notify Gamemode Running Changed
	function notifyGamemodeRunningChanged (self, bRunning: bool): nil
	--- Notify Config Changed
	function notifyConfigChanged (self): nil
	--- Get Trap Descriptor
	function getTrapDescriptor (self, Index: int32): ScraprunTrapDescriptor?
	--- Get Trap Bundle Name
	function getTrapBundleName (self): String
	--- Get Num Traps
	function getNumTraps (self): int32
end

declare extern type ScraprunTrapInterface_Class with
end
declare ScraprunTrapInterface: ScraprunTrapInterface_Class

--- Screenshot
declare extern type Screenshot with
end

declare extern type Screenshot_Class with
	--- Takes a high-res screenshot at a given resolution. Screenshots are saved to Documents/Another-Axiom/A2/Screenshots
	--- @param Width Width of the screenshot in pixels
	--- @param Height Height of the screenshot in pixels
	takeScreenshot: (Width: uint32, Height: uint32) -> String
end
declare Screenshot: Screenshot_Class

--- Shooting Training Component
declare extern type ShootingTrainingComponent extends LuauBehavior with
	blueprintOnDiscSpawned: {
		Listen: (callback: (disc: DiscEntity) -> ()) -> number,
	}
	blueprintOnDisabled: {
		Listen: (callback: () -> ()) -> number,
	}
	blueprintOnEnabled: {
		Listen: (callback: () -> ()) -> number,
	}
	blueprintEndBecausePlayerLeft: {
		Listen: (callback: () -> ()) -> number,
	}
	spawnNextBall: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Spawn Next Ball on Server
	function spawnNextBallOnServer (self): nil
	--- Set Most Goals on Difficulty
	function setMostGoalsOnDifficulty (self, Difficulty: int32, NewMostGoals: int32, PlayerName: String): nil
	--- Set Difficulty
	function setDifficulty (self, NewDifficulty: int32): nil
	--- Request Training Ball at Location
	function requestTrainingBallAtLocation (self, Location: Vector, Rotation: Vector): DiscEntity?
	--- Player Has Joined
	function playerHasJoined (self): nil
	--- Lua Enable
	function luaEnable (self): nil
	--- Lua Disable
	function luaDisable (self): nil
	--- Get Relevant Pawn
	function getRelevantPawn (self): VRPawn?
	--- End Because Player Left
	function endBecausePlayerLeft (self): nil
end

declare extern type ShootingTrainingComponent_Class with
end
declare ShootingTrainingComponent: ShootingTrainingComponent_Class

--- Spectator Camera
declare extern type SpectatorCamera with
	--- The current position of the camera (before smoothing). Setting this will change the position of this camera in game.
	position: Vector
	--- The current rotation of the camera (before smoothing). Setting this will change the rotation of this camera in game.
	rotation: Quat
	--- The current vertical field of view of the camera in degrees (before smoothing). Setting this will change the field of view of this camera in game.
	fieldOfView: float
	--- How much smoothing is applied to the position. This number is the time it takes for the position to reach 50% of the target value.
	positionSmoothing: float
	--- How much smoothing is applied to the rotation. This number is the time it takes for the rotation to reach 50% of the target value.
	rotationSmoothing: float
	--- How much smoothing is applied to the field of view. This number is the time it takes for the field of view to reach 50% of the target value.
	fieldOfViewSmoothing: float
	--- The angular distance offset (radians) for rotation to occur
	rotationDeadzone: float
	--- Whether this camera is set as the active camera. There can only be one active camera at a time.
	isActive: bool
	--- This is true when another camera script is following this camera. Usually you want to enable your camera script inputs when this is true.
	isFollowed: bool
	isTransitioning: bool
	followedCamera: SpectatorCamera?
	--- The near clip plane of the camera. This is the closest distance that the camera will render objects.
	nearClippingPlane: float
	--- If name tags are visible in game. Defaults to true
	showNameTags: bool
	--- If true, this camera's tick() runs every frame, even when the camera is neither active nor being followed. Defaults to false.
	alwaysTick: bool
	--- If the closest head to the camera should be visible
	hideNearestHead: bool
	--- Shows or hides quest items and progress for the player(s) with the given player name.
	function showQuestsForPlayerByName (self, PlayerName: String, bShowQuests: bool): bool
	--- Shows or hides quest items and progress for the player with the given ID.
	function showQuestsForPlayerById (self, PlayerId: int32, bShowQuests: bool): bool
	--- Shows the requested emote by index on the spectator model. 0 clears the emote.
	function setEmote (self, Index: uint8): nil
	--- Rotates the camera so the forward vector points at the target position. Uses the global up vector as the up vector.
	function lookAtBasic (self, Target: Vector): nil
	--- Rotates the camera so the forward vector points at the target position.
	function lookAt (self, Target: Vector, UpVector: Vector): nil
	--- Gets the actual rotation of the camera after smoothing is applied.
	function getSmoothedRotation (self): Quat
	--- Gets the actual position of the camera after smoothing is applied.
	function getSmoothedPosition (self): Vector
	--- Returns the index of the emote currently shown on the spectator model. 0 means no emote. The emote is shared by all camera scripts.
	function getEmote (self): uint8
	--- Gets the actual field of view of the camera after smoothing is applied.
	function getSmoothedFieldOfView (self): float
	--- TODO deprecated. Use the SpectatorGamemodes class instead
	function getClosestGamemodeSlot (self): ModuleStateSpectatorLuaApi?
	--- Once set, the camera will follow the target camera. If nil, the camera will stop following.
	function followCamera (self, camera: SpectatorCamera?): nil
	--- Cast Sphere
	function castSphere (self, Start: Vector, _end: Vector, Radius: float): RayHit
	--- Cast Ray from Mouse
	function castRayFromMouse (self): RayHit
	--- Performs a raycast starting at the start position and ending at the end position. Returns a RayHit object.
	function castRay (self, Start: Vector, _end: Vector): RayHit
	---  Luau Set Show Name Tags
	function _LuauSetShowNameTags (self, Visible: bool): nil
	---  Luau Get Show Name Tags
	function _LuauGetShowNameTags (self): bool
end

declare extern type SpectatorCamera_Class with
end
declare SpectatorCamera: SpectatorCamera_Class

--- Spectator Debug
declare extern type SpectatorDebug with
	--- Manually trigger goal explosion effects
	goalExplosions: bool
	--- If the scraprun spinners should spin
	scrapRunSpinners: bool
	--- Enable or disable the ball place visual in the center of arenas
	placeBallHereVisuals: bool
	--- Multiplier for scale of all balls in the replay
	replayBallScaleMultiplier: float
end

declare extern type SpectatorDebug_Class with
end
declare SpectatorDebug: SpectatorDebug_Class

--- Spectator Gamemodes
declare extern type SpectatorGamemodes with
end

declare extern type SpectatorGamemodes_Class with
	--- List Gamemodes
	listGamemodes: () -> Array<ModuleStateSpectatorLuaApi>
	--- List Gamemode Ids
	listGamemodeIds: () -> Array<String>
	--- Get Gamemode Data
	getGamemodeData: (SlotId: String) -> SpectatorGamemodeData
	--- Get Gamemode
	getGamemode: (SlotId: String) -> ModuleStateSpectatorLuaApi?
end
declare SpectatorGamemodes: SpectatorGamemodes_Class

--- Change game settings from within luau
declare extern type Settings with
end

declare extern type Settings_Class with
	--- Mute a player by name
	mutePlayerByName: (PlayerName: String, bShouldMute: bool) -> bool
	--- Returns true if the user has enabled the option to control replays from luau
	getLuauReplayControlAllowed: () -> bool
end
declare Settings: Settings_Class

--- Utility functions for managing connections to game servers
declare extern type Network with
end

declare extern type Network_Class with
	--- Joins the server you last joined in headset. Returns false if not signed in or called again within a few seconds.
	joinHeadsetServer: () -> bool
	--- Returns the name of the station we are currently connected to. Returns an empty string if not connected.
	getCurrentServer: () -> String
	--- Disconnects from the current server if connected. Returns true on success, false otherwise.
	disconnectFromServer: () -> bool
	--- Connect to a game server using the given station name
	connectToServer: (StationName: String) -> bool
end
declare Network: Network_Class

--- Team Based Component
declare extern type TeamBasedComponent extends LuauBehavior with
	teamColorsChanged: {
		Listen: (callback: (primary: LinearColor, secondary: LinearColor) -> ()) -> number,
	}
end

declare extern type TeamBasedComponent_Class with
end
declare TeamBasedComponent: TeamBasedComponent_Class

--- Team Change Component
declare extern type TeamChangeComponent extends LuauBehavior with
	teamSize: int32
	teamMaxSize: int32
	teamSizeIncreased: {
		Listen: (callback: (teamSize: int32, teamIndex: int32) -> ()) -> number,
	}
	teamSizeDecreased: {
		Listen: (callback: (teamSize: int32, teamIndex: int32) -> ()) -> number,
	}
	--- Get Team Size
	function getTeamSize (self): int32
end

declare extern type TeamChangeComponent_Class with
end
declare TeamChangeComponent: TeamChangeComponent_Class

--- Text Actor
declare extern type TextActor extends Actor with
	currentTextProperties: TextProperties
	--- Set Text and Color
	function setTextAndColor (self, Text: String, Color: LinearColor): nil
	--- Set Text
	function setText (self, Text: String): nil
	--- Set Max Draw Distance
	function setMaxDrawDistance (self, NewMaxDrawDistance: float): nil
	--- Set Color
	function setColor (self, Color: LinearColor): nil
end

declare extern type TextActor_Class with
end
declare TextActor: TextActor_Class

--- Ticket Manager Spawner Component
declare extern type TicketManagerSpawnerComponent extends LuauBehavior with
	--- Kill Ticket Manager
	function killTicketManager (self): nil
	--- Get Spawned Ticket Manager
	function getSpawnedTicketManager (self): TicketManager?
end

declare extern type TicketManagerSpawnerComponent_Class with
end
declare TicketManagerSpawnerComponent: TicketManagerSpawnerComponent_Class

--- Timer Component
declare extern type TimerComponent extends LuauBehavior with
	finished: {
		Listen: (callback: () -> ()) -> number,
	}
	finished2: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Stop and Reset Timer
	function stopAndResetTimer (self): nil
	--- Start Count Up from Zero
	function startCountUpFromZero (self): nil
	--- Start
	function start (self, length: float): nil
end

declare extern type TimerComponent_Class with
end
declare TimerComponent: TimerComponent_Class

--- Toggleable Component
declare extern type ToggleableComponent extends LuauBehavior with
	isEnabled: bool
	togglingPlayer: int32
	blueprintOnDisabled: {
		Listen: (callback: () -> ()) -> number,
	}
	blueprintOnDisabledWithPlayerIndex: {
		Listen: (callback: (playerIndex: int32) -> ()) -> number,
	}
	blueprintOnEnabled: {
		Listen: (callback: () -> ()) -> number,
	}
	blueprintOnEnabledWithPlayerIndex: {
		Listen: (callback: (playerIndex: int32) -> ()) -> number,
	}
	--- Lua Enable
	function luaEnable (self): nil
	--- Lua Disable
	function luaDisable (self): nil
end

declare extern type ToggleableComponent_Class with
end
declare ToggleableComponent: ToggleableComponent_Class

--- VRPawn
declare extern type VRPawn extends Actor with
	onBeforeDestroy: {
		Listen: (callback: (pawn: VRPawn) -> ()) -> number,
	}
	onKnockedBackByPlayerEvent: {
		Listen: (callback: (player: VRPawn, impulse: Vector, itemId: String) -> ()) -> number,
	}
	onKnockedPlayerBackEvent: {
		Listen: (callback: (player: VRPawn, impulse: Vector, itemId: String) -> ()) -> number,
	}
	onClientReceivedMessageLuau: {
		Listen: (callback: (player: VRPawn, content: String) -> ()) -> number,
	}
	onTackledEvent: {
		Listen: (callback: (tackleEvent: A2TackleEvent) -> ()) -> number,
	}
	onTackledPlayerEvent: {
		Listen: (callback: (player: VRPawn, tackleEvent: A2TackleEvent) -> ()) -> number,
	}
	onPlayerTackledUsEvent: {
		Listen: (callback: (player: VRPawn, tackleEvent: A2TackleEvent) -> ()) -> number,
	}
	--- Call this function from the server on any pawn to teleport them.
	--- LoadingTime = 0.95 is a good default.
	function teleportPawnWithLoadingLuau (self, TargetPos: Vector, TargetRot: Quat, TargetVelocity: Vector, LoadingTime: float, bDisableSoundDuringLoad: bool, bFaceTargetRotation: bool): nil
	--- Shows the provided message on the player's HUD for the specified duration.
	function showHUDMessageLuau (self, Message: String, Duration: float): nil
	--- Set Quest Completed from Local Client
	function setQuestCompletedFromLocalClient (self, String: String): nil
	--- Set Max Speed
	function setMaxSpeed (self, speed: float): nil
	--- Setting to true restricts the player from using wieldable items. Generally paired with "SetHeartCoreLockedLuau".
	--- Avoid using alongside "Team Changer" components, this should only be used for custom team behaviors with "setColorAndTeamIndex".
	function setItemsRestrictedLuau (self, bRestricted: bool): nil
	--- Setting to true prevents the player from pulling their heart core item out. Generally paired with "SetItemsRestrictedLuau".
	--- You may also want to call "ResetHeartBallLuau" to despawn any existing heart core item.
	--- Avoid using alongside "Team Changer" components, this should only be used for custom team behaviors with "setColorAndTeamIndex".
	function setHeartCoreLockedLuau (self, bLocked: bool): nil
	--- Setting to true forceably disables the pawn's personal bubble. Server only
	function setForceDisablePersonalBubbleLuau (self, bEnabled: bool): nil
	--- Set Boost Economy Enabled Luau
	function setBoostEconomyEnabledLuau (self, bEnabled: bool): nil
	--- Server Reward Featured Cosmetic
	function serverRewardFeaturedCosmetic (self): bool
	--- Sends a message containing the provided string to the client locally controlling the pawn.
	--- Received via OnClientReceivedMessageLuau.
	function sendClientMessageLuau (self, Content: String): nil
	--- Plays the provided audio on the player's client. See A2SoundPlayer for associated sound indices.
	function sendAudioPingLuau (self, SoundIndex: int32): nil
	--- Reset Heart Ball Luau
	function resetHeartBallLuau (self): nil
	--- Applies knockback to another pawn like a PVP weapon. Knockback limit is +- 5000 per axis. Grab/slippery duration caps at 5 seconds. Server only
	function knockbackOtherPawnLuau (self, OtherPawn: VRPawn?, Impulse: Vector, bAddToPushOffMomentum: bool, bBreakClimbingGrip: bool, GrabDisableDuration: float, SlipperyDuration: float): nil
	--- Get VRPawn Velocity
	function getVRPawnVelocity (self): Vector
	--- Get Updated Head Rotation
	function getUpdatedHeadRotation (self): Quat
	--- Get Updated Head Location
	function getUpdatedHeadLocation (self): Vector
	--- 0 is left hand, 1 is right hand
	function getUpdatedHandRotation (self, HandID: int32): Quat
	--- 0 is left hand, 1 is right hand
	function getUpdatedHandLocation (self, HandID: int32): Vector
	--- Get Team Component
	function getTeamComponent (self): A2PlayerTeamComponent?
	--- Get Server World Time Delta
	function getServerWorldTimeDelta (self): double
	--- Get Server World Time
	function getServerWorldTime (self): double
	--- Get Player Index
	function getPlayerIndex (self): int32
	--- Get Party Id
	function getPartyId (self): int32
	--- Get Item Quantity Owned Luau
	function getItemQuantityOwnedLuau (self, InItemId: String): int32
	--- Get Is Item Owned Luau
	function getIsItemOwnedLuau (self, InItemId: String): bool
	--- Get Equipped Item Id at Slot Luau
	function getEquippedItemIdAtSlotLuau (self, SlotIndex: int32): String
	--- Get Entity
	function getEntity (self): A2PlayerEntity?
	--- Get Diff from Server Time
	function getDiffFromServerTime (self, timestamp: double): double
	--- End Cosmetic Overrides Luau
	function endCosmeticOverridesLuau (self, Tag: String): nil
	--- Emit Stat Event from Local Client
	function emitStatEventFromLocalClient (self, String: String, I: int32): nil
	--- Client Set Quest Completed
	function client_SetQuestCompleted (self, String: String): nil
	--- Client Emit Stat Event
	function client_EmitStatEvent (self, String: String, I: int32): nil
	--- Clamp Current Speed
	function clampCurrentSpeed (self, clamp: float): nil
	--- Begin Cosmetic Override Luau
	function beginCosmeticOverrideLuau (self, Tag: String, ItemId: String, Slot: int32): bool
end

declare extern type VRPawn_Class with
	--- Get Team Index by ID
	getTeamIndexByID: (id: int32) -> int32
	--- Get Position by ID
	getPositionByID: (id: int32) -> Vector
	--- Get Player Name
	getPlayerName: (ID: int32) -> String
	--- Get Player by ID
	getPlayerByID: (id: int32) -> VRPawn?
	--- This function returns the player index that was given on the server during SpawnVRPawn(). It is NOT the local
	--- player number used to get controllers, etc.
	getLocalPlayerIndex: () -> int32
	--- Gets the local VR Pawn of your player
	--- @param World The world of the player
	getLocalPlayer: () -> VRPawn?
end
declare VRPawn: VRPawn_Class

--- Functions for drawing objects in the world on the local spectator client
declare extern type WorldDraw with
end

declare extern type WorldDraw_Class with
	--- Spawns a dynamic point light in the world. Returns nil if the light failed to spawn
	spawnPointLight: (Position: Vector, Intensity: float, Color: Vector, Radius: float) -> LuauPointLight?
	--- Spawns a mesh in the world
	spawnMesh: () -> LuauMesh?
	--- Draws a triangle in space, color values are from 0-1, lifetime of 0 means it will not be cleared.
	--- @param Color RGB color with values from 0-1
	--- @param Lifetime Lifetime of 0 means it will not be cleared
	drawTriangle: (Point1: Vector, Point2: Vector, Point3: Vector, Color: LinearColor, Lifetime: float) -> nil
	--- Draws a point in space. Points are scaled in screen space
	--- @param R Red value from 0-1
	--- @param G Green value from 0-1
	--- @param B Blue value from 0-1
	--- @param PointSize Size of the point in screen space
	--- @param Lifetime Lifetime of 0 means it will not be cleared
	drawPoint: (Position: Vector, R: float, G: float, B: float, PointSize: float, Lifetime: float) -> nil
	--- Draws a line in space
	--- @param R Red value from 0-1
	--- @param G Green value from 0-1
	--- @param B Blue value from 0-1
	--- @param Thickness Thickness of the line in world units
	--- @param Lifetime Lifetime of 0 means it will not be cleared
	drawLine: (StartPos: Vector, EndPos: Vector, R: float, G: float, B: float, Thickness: float, Lifetime: float) -> nil
	--- Removes all custom spawned lights from the scene
	clearLights: () -> nil
	--- Clears all lines, points, lights, and meshes
	clearAll: () -> nil
	--- Clears all lines and points. Lights and meshes are left alone.
	clear: () -> nil
end
declare WorldDraw: WorldDraw_Class

--- BP Game State Manager
declare extern type GameStateManagerBlueprintComponent extends Actor with
	--- Remove All Spleef Tiles
	function removeAllSpleefTiles (self): nil
	--- Play Scraprun VOEvent
	function playScraprunVOEvent (self, EventNum: int32): nil
	--- Play Turnover Event
	function playTurnoverEvent (self): nil
	--- Play Especially Good Shot Event
	function playEspeciallyGoodShotEvent (self): nil
	--- Play Shot Event
	function playShotEvent (self): nil
	--- Play Clear Event
	function playClearEvent (self): nil
	--- Play Save Event
	function playSaveEvent (self): nil
end

declare extern type GameStateManagerBlueprintComponent_Class with
end
declare GameStateManagerBlueprintComponent: GameStateManagerBlueprintComponent_Class

--- Prefab BP Gravity Volume Movable
declare extern type GravityVolumeMovableComponent extends Actor with
	--- Set Gravity Strength
	function setGravityStrength (self, NewStrength: double): nil
end

declare extern type GravityVolumeMovableComponent_Class with
end
declare GravityVolumeMovableComponent: GravityVolumeMovableComponent_Class

--- Prefab BP Gravity Volume
declare extern type GravityVolumeComponent extends Actor with
	--- Set Gravity Strength
	function setGravityStrength (self, NewStrength: double): nil
end

declare extern type GravityVolumeComponent_Class with
end
declare GravityVolumeComponent: GravityVolumeComponent_Class

--- LE BP ZDrift Gamemode
declare extern type LE_BP_ZDriftGamemode_C extends Actor with
	--- Server Set Team Walls Active
	function serverSetTeamWallsActive (self, Active: bool): nil
	--- Server Do Round Reset
	function serverDoRoundReset (self, TeamScored: int32): nil
end

declare extern type LE_BP_ZDriftGamemode_C_Class with
end
declare LE_BP_ZDriftGamemode_C: LE_BP_ZDriftGamemode_C_Class

--- LE BP Teleporter
declare extern type TeleporterComponent extends Actor with
	--- Set Teleport Location Relative to Module Slot
	function setTeleportLocationRelativeToModuleSlot (self, LocationRelativeToModuleSlot: Vector): nil
	--- De Activate Teleporter
	function deActivateTeleporter (self): nil
	--- Activate Teleporter
	function activateTeleporter (self): nil
end

declare extern type TeleporterComponent_Class with
end
declare TeleporterComponent: TeleporterComponent_Class

--- BP Scraprun Scoreboard Global
declare extern type BP_Scraprun_Scoreboard_Global extends Actor with
	gameStateManager: GameStateManagerBlueprintComponent?
	--- Set Course Name
	function setCourseName (self, CourseName: String): nil
	--- Set Gamestate Manager
	function setGamestateManager (self, GameStateManager: GameStateManagerBlueprintComponent?): nil
	--- Reset Scoreboard
	function resetScoreboard (self): nil
	--- Update Winning Team
	function updateWinningTeam (self, inStats: ScraprunStats): nil
end

declare extern type BP_Scraprun_Scoreboard_Global_Class with
end
declare BP_Scraprun_Scoreboard_Global: BP_Scraprun_Scoreboard_Global_Class

--- BP Scraprun Moving Mesh
declare extern type MovingMeshTest extends ScraprunActor with
	speed: double
end

declare extern type MovingMeshTest_Class with
end
declare MovingMeshTest: MovingMeshTest_Class

--- BP Scraprun Match Type Board
declare extern type BP_Scraprun_MatchTypeBoard extends Actor with
	--- Update Prize Match Req
	function updatePrizeMatchReq (self, runnerReq: int32, scrapperReq: int32, playerReq: int32): nil
	--- Init Match Board
	function initMatchBoard (self): nil
	--- Update Player Counts
	function updatePlayerCounts (self, Runner_Count: int32, Scrapper_Count: int32): nil
end

declare extern type BP_Scraprun_MatchTypeBoard_Class with
end
declare BP_Scraprun_MatchTypeBoard: BP_Scraprun_MatchTypeBoard_Class

--- BP Explosion
declare extern type BP_Explosion extends DiscEntity with
	explosionForce: double
	hidingLocation: Vector
	initialDropForce: double
end

declare extern type BP_Explosion_Class with
end
declare BP_Explosion: BP_Explosion_Class

--- BP Scraprun Catcher
declare extern type BP_Scraprun_Catcher extends Actor with
	defaultCatcherMoveSpeed: double
	inputController: BP_RemoteTransmitter_Joystick?
	inputButton: BP_PushButton?
	theBomb: BP_Explosion?
end

declare extern type BP_Scraprun_Catcher_Class with
end
declare BP_Scraprun_Catcher: BP_Scraprun_Catcher_Class

--- BP Scraprun Scoreboard
declare extern type BP_ScraprunScoreboard extends Actor with
	--- Set Scraprun Stats
	function setScraprunStats (self, ScraprunStats: ScraprunStats): nil
end

declare extern type BP_ScraprunScoreboard_Class with
end
declare BP_ScraprunScoreboard: BP_ScraprunScoreboard_Class

--- BP Scraprun Quests
declare extern type BP_ScraprunQuests extends Actor with
	--- On Match Finished
	function onMatchFinished (self, inScraprunStats: ScraprunStats): nil
end

declare extern type BP_ScraprunQuests_Class with
end
declare BP_ScraprunQuests: BP_ScraprunQuests_Class

--- BP Scraprun Killer Area
declare extern type BP_ScraprunKillerArea_C extends ScraprunActor with
	--- Start Last Trap
	function startLastTrap (self): nil
	--- Start Warning
	function startWarning (self): nil
end

declare extern type BP_ScraprunKillerArea_C_Class with
end
declare BP_ScraprunKillerArea_C: BP_ScraprunKillerArea_C_Class

--- BP Scraprun FXManager
declare extern type BP_ScraprunFXManager extends Actor with
	warningSigns: Array<BP_ScraprunWarningFX>
	--- Reset FX
	function resetFX (self): nil
	--- Game Over Warning
	function gameOverWarning (self): nil
	--- Last Trap Warning
	function lastTrapWarning (self): nil
end

declare extern type BP_ScraprunFXManager_Class with
end
declare BP_ScraprunFXManager: BP_ScraprunFXManager_Class

--- BP Scraprun End Trap
declare extern type BP_ScraprunEndTrap_C extends ScraprunActor with
	matchType: int32
	--- Update Match Type
	function updateMatchType (self, matchType: int32): nil
end

declare extern type BP_ScraprunEndTrap_C_Class with
end
declare BP_ScraprunEndTrap_C: BP_ScraprunEndTrap_C_Class

--- BP Remote Control Ball
declare extern type BP_RemoteControlBall extends DiscEntity with
	--- Reset to Origin Pos
	function resetToOriginPos (self): nil
end

declare extern type BP_RemoteControlBall_Class with
end
declare BP_RemoteControlBall: BP_RemoteControlBall_Class

--- BP Presence Zone
declare extern type BP_PresenceZone extends A2PresenceZone with
	presenceString: String
end

declare extern type BP_PresenceZone_Class with
end
declare BP_PresenceZone: BP_PresenceZone_Class

--- BPI Grenade Explosion
declare extern type BPI_GrenadeExplosion_C with
	--- Fire VFX
	function fire_VFX (self): nil
end

declare extern type BPI_GrenadeExplosion_C_Class with
end
declare BPI_GrenadeExplosion_C: BPI_GrenadeExplosion_C_Class

--- BP Impulse Grenade Bucket
declare extern type BP_ImpulseGrenadeBucket_C extends Actor with
	timeToRegenerateGrenade: double
	totalLiveGrenadesAllowed: int32
end

declare extern type BP_ImpulseGrenadeBucket_C_Class with
end
declare BP_ImpulseGrenadeBucket_C: BP_ImpulseGrenadeBucket_C_Class

--- BP Heartball Door
declare extern type heartballdoor extends Actor with
	openDuration: float
end

declare extern type heartballdoor_Class with
end
declare heartballdoor: heartballdoor_Class

--- BP GHS Timer
declare extern type BP_GHS_Timer_C extends Actor with
	maxTime: double
	crystalValue: double
	onTimerEnd: {
		Listen: (callback: () -> ()) -> number,
	}
	onTimerTick: {
		Listen: (callback: (currentTime: double) -> ()) -> number,
	}
	--- Stop Timer
	function stopTimer (self): nil
	--- Deposit Crystal
	function depositCrystal (self, Player: VRPawn?): nil
	--- Start Timer
	function startTimer (self): nil
end

declare extern type BP_GHS_Timer_C_Class with
end
declare BP_GHS_Timer_C: BP_GHS_Timer_C_Class

--- BP Airlock Door Checkpoint
declare extern type BP_AirlockDoor_Checkpoint extends Actor with
	checkpointSignage: Array<BP_Signs_3DTracking>
	--- Set Checkpoint State Active
	function setCheckpointStateActive (self): nil
	--- Update Checkpoint State
	function updateCheckpointState (self, Index: int32): nil
end

declare extern type BP_AirlockDoor_Checkpoint_Class with
end
declare BP_AirlockDoor_Checkpoint: BP_AirlockDoor_Checkpoint_Class

--- BP Driftball Control Panel
declare extern type DriftballControlPanelBlueprintComponent extends Actor with
	--- Set Is Restartable
	function setIsRestartable (self, bNewIsRestartable: bool): nil
end

declare extern type DriftballControlPanelBlueprintComponent_Class with
end
declare DriftballControlPanelBlueprintComponent: DriftballControlPanelBlueprintComponent_Class

--- BP Speaker LE
declare extern type BP_Speaker_LE_C extends Actor with
	--- Play Sound
	function playSound (self, Sound_Name: String): nil
end

declare extern type BP_Speaker_LE_C_Class with
end
declare BP_Speaker_LE_C: BP_Speaker_LE_C_Class

--- BP Deathrun Reset Teleporter
declare extern type DeathrunResetTeleporterComponent extends Actor with
	--- Toggle Regular Reset Teleporter
	function toggleRegularResetTeleporter (self): nil
	--- Toggle Spleef Teleporter
	function toggleSpleefTeleporter (self): nil
end

declare extern type DeathrunResetTeleporterComponent_Class with
end
declare DeathrunResetTeleporterComponent: DeathrunResetTeleporterComponent_Class

--- BP Golf Tee
declare extern type GolfTeeComponent extends GolfTee with
	holeInfo: Text
	onManualStart: {
		Listen: (callback: () -> ()) -> number,
	}
	onManualDespawn: {
		Listen: (callback: () -> ()) -> number,
	}
	onManualReset: {
		Listen: (callback: () -> ()) -> number,
	}
	onManualEnd: {
		Listen: (callback: () -> ()) -> number,
	}
	--- Reset Stored Score
	function resetStoredScore (self, PlayerID: int32): nil
	--- Set Enable Arrow
	function setEnableArrow (self, Enabled: bool): nil
end

declare extern type GolfTeeComponent_Class with
end
declare GolfTeeComponent: GolfTeeComponent_Class

--- BP Golf Ball Display
declare extern type BP_GolfBallDisplay_C extends DiscEntity with
	strokeCount: int32
end

declare extern type BP_GolfBallDisplay_C_Class with
end
declare BP_GolfBallDisplay_C: BP_GolfBallDisplay_C_Class

--- Trap Grab Pillar Poles
declare extern type Trap_GrabPillarPoles extends ScraprunActor with
end

declare extern type Trap_GrabPillarPoles_Class with
end
declare Trap_GrabPillarPoles: Trap_GrabPillarPoles_Class

--- Trap Avoid Laser Corner No Collision
declare extern type Trap_avoidLaserCorner_noCollision extends Actor with
end

declare extern type Trap_avoidLaserCorner_noCollision_Class with
end
declare Trap_avoidLaserCorner_noCollision: Trap_avoidLaserCorner_noCollision_Class

--- Trap Avoid Laser Corner Block All
declare extern type Trap_avoidLaserCorner_blockAll extends Actor with
end

declare extern type Trap_avoidLaserCorner_blockAll_Class with
end
declare Trap_avoidLaserCorner_blockAll: Trap_avoidLaserCorner_blockAll_Class

--- LE BP Signs 3DTracking
declare extern type BP_Signs_3DTracking extends Actor with
end

declare extern type BP_Signs_3DTracking_Class with
end
declare BP_Signs_3DTracking: BP_Signs_3DTracking_Class

--- Bp Scraprun Trap Easy Stepping Stones
declare extern type steppingStonetrap extends ScraprunActor with
end

declare extern type steppingStonetrap_Class with
end
declare steppingStonetrap: steppingStonetrap_Class

--- BP Scrap Run RCBall Maze
declare extern type BP_ScrapRun_RCBallMaze extends ScraprunActor with
end

declare extern type BP_ScrapRun_RCBallMaze_Class with
end
declare BP_ScrapRun_RCBallMaze: BP_ScrapRun_RCBallMaze_Class

--- Bp Scraprun Cornertrap Twopaths 1
declare extern type bp_scraprun_cornertrap_twopaths1 extends ScraprunActor with
end

declare extern type bp_scraprun_cornertrap_twopaths1_Class with
end
declare bp_scraprun_cornertrap_twopaths1: bp_scraprun_cornertrap_twopaths1_Class

--- BP Scrap Run Corner Trap Monkey Bars 1
declare extern type BP_scrapRun_cornerTrap_monkeyBars1 extends ScraprunActor with
end

declare extern type BP_scrapRun_cornerTrap_monkeyBars1_Class with
end
declare BP_scrapRun_cornerTrap_monkeyBars1: BP_scrapRun_cornerTrap_monkeyBars1_Class

--- BP Scraprun Cornertrap Fork 1
declare extern type BP_scraprun_cornertrap_fork1 extends ScraprunActor with
end

declare extern type BP_scraprun_cornertrap_fork1_Class with
end
declare BP_scraprun_cornertrap_fork1: BP_scraprun_cornertrap_fork1_Class

--- BP Scraprun Corner Trap Easy Columns
declare extern type CornerTrap_EasyColumns extends ScraprunActor with
end

declare extern type CornerTrap_EasyColumns_Class with
end
declare CornerTrap_EasyColumns: CornerTrap_EasyColumns_Class

--- BP Scrap Run Corner Traps Platforms 1
declare extern type BP_scrapRun_cornerTraps_platforms1 extends ScraprunActor with
end

declare extern type BP_scrapRun_cornerTraps_platforms1_Class with
end
declare BP_scrapRun_cornerTraps_platforms1: BP_scrapRun_cornerTraps_platforms1_Class

--- BP Scrap Run Corner Traps Curved Path 1
declare extern type BP_scrapRun_cornerTraps_curvedPath1 extends ScraprunActor with
end

declare extern type BP_scrapRun_cornerTraps_curvedPath1_Class with
end
declare BP_scrapRun_cornerTraps_curvedPath1: BP_scrapRun_cornerTraps_curvedPath1_Class

--- BP Scraprun Cornertraps Asteroids 1
declare extern type BP_scraprun_cornertraps_asteroids1 extends ScraprunActor with
end

declare extern type BP_scraprun_cornertraps_asteroids1_Class with
end
declare BP_scraprun_cornertraps_asteroids1: BP_scraprun_cornertraps_asteroids1_Class

--- BP Scraprun Warning FX
declare extern type BP_ScraprunWarningFX extends Actor with
end

declare extern type BP_ScraprunWarningFX_Class with
end
declare BP_ScraprunWarningFX: BP_ScraprunWarningFX_Class

--- BP Scraprun Stats Tracker
declare extern type BP_ScraprunStatsTracker extends ScraprunStatsTracker with
end

declare extern type BP_ScraprunStatsTracker_Class with
end
declare BP_ScraprunStatsTracker: BP_ScraprunStatsTracker_Class

--- BP Scraprun Floating Platform
declare extern type floatingPlatform1 extends ScraprunActor with
end

declare extern type floatingPlatform1_Class with
end
declare floatingPlatform1: floatingPlatform1_Class

--- BP Replicated Push Button
declare extern type BP_PushButton extends A2ReplicatedPushButtonActor with
end

declare extern type BP_PushButton_Class with
end
declare BP_PushButton: BP_PushButton_Class

--- BP Remote Transmitter Joystick
declare extern type BP_RemoteTransmitter_Joystick extends A2RemoteControlBallTransmitter with
end

declare extern type BP_RemoteTransmitter_Joystick_Class with
end
declare BP_RemoteTransmitter_Joystick: BP_RemoteTransmitter_Joystick_Class

--- BP Empty Scene
declare extern type BP_Empty_Scene extends Actor with
end

declare extern type BP_Empty_Scene_Class with
end
declare BP_Empty_Scene: BP_Empty_Scene_Class

--- BP Crank
declare extern type BP_Crank extends A2CrankActor with
end

declare extern type BP_Crank_Class with
end
declare BP_Crank: BP_Crank_Class

--- BP Trap Trap Door
declare extern type TrapDoor extends ScraprunActor with
end

declare extern type TrapDoor_Class with
end
declare TrapDoor: TrapDoor_Class

--- BP Trap Spinner
declare extern type TrapSpinnerComponent extends ScraprunActor with
end

declare extern type TrapSpinnerComponent_Class with
end
declare TrapSpinnerComponent: TrapSpinnerComponent_Class

--- BP Trap Rotating Platform
declare extern type TrapRotatingPlatformComponent extends ScraprunActor with
end

declare extern type TrapRotatingPlatformComponent_Class with
end
declare TrapRotatingPlatformComponent: TrapRotatingPlatformComponent_Class

--- BP Trap Falling Block
declare extern type TrapFallingBlock extends ScraprunActor with
end

declare extern type TrapFallingBlock_Class with
end
declare TrapFallingBlock: TrapFallingBlock_Class

--- BP Sliding Platform
declare extern type SlidingPlatformComponent extends ScraprunActor with
end

declare extern type SlidingPlatformComponent_Class with
end
declare SlidingPlatformComponent: SlidingPlatformComponent_Class

--- BP Scraprun Trap Descriptor
declare extern type BP_ScraprunTrapDescriptor extends ScraprunTrapDescriptor with
end

declare extern type BP_ScraprunTrapDescriptor_Class with
end
declare BP_ScraprunTrapDescriptor: BP_ScraprunTrapDescriptor_Class

--- Team Color
declare extern type TeamColor with
	primary: Color
	secondary: Color
	teamLogoIndex: int32
	teamName: Name
	teamRowId: Name
end

declare extern type TeamColor_Class with
	--- Constructor
	new:
		((primary: Color, secondary: Color, teamLogoIndex: int32, teamName: Name, teamRowId: Name) -> TeamColor)
		& (({primary: Color?, secondary: Color?, teamLogoIndex: int32?, teamName: Name?, teamRowId: Name?}) -> TeamColor)
end
declare TeamColor: TeamColor_Class

--- Progression Quest Reference
declare extern type ProgressionQuestReference with
	guid: Guid
end

declare extern type ProgressionQuestReference_Class with
	--- Constructor
	new:
		((guid: Guid) -> ProgressionQuestReference)
		& (({guid: Guid?}) -> ProgressionQuestReference)
end
declare ProgressionQuestReference: ProgressionQuestReference_Class

--- Timed Quest Speed
declare extern type TimedQuestSpeed with
	questReward: ProgressionQuestReference
	seconds: float
end

declare extern type TimedQuestSpeed_Class with
	--- Constructor
	new:
		((questReward: ProgressionQuestReference, seconds: float) -> TimedQuestSpeed)
		& (({questReward: ProgressionQuestReference?, seconds: float?}) -> TimedQuestSpeed)
end
declare TimedQuestSpeed: TimedQuestSpeed_Class

--- Mesh Instance
declare extern type MeshInstance with
	transform: Transform
	--- Properties set via the LE and Sandbox Engine
	visuals: MeshVisuals
	physics: MeshPhysics
end

declare extern type MeshInstance_Class with
	--- Constructor
	new:
		((transform: Transform, visuals: MeshVisuals, physics: MeshPhysics) -> MeshInstance)
		& (({transform: Transform?, visuals: MeshVisuals?, physics: MeshPhysics?}) -> MeshInstance)
end
declare MeshInstance: MeshInstance_Class

--- Mesh Physics
declare extern type MeshPhysics with
	physicsMaterial: uint16
	collisionPreset: uint16
	customCollisionSettings: CollisionResponseContainer
end

declare extern type MeshPhysics_Class with
	--- Constructor
	new:
		((physicsMaterial: uint16, collisionPreset: uint16, customCollisionSettings: CollisionResponseContainer) -> MeshPhysics)
		& (({physicsMaterial: uint16?, collisionPreset: uint16?, customCollisionSettings: CollisionResponseContainer?}) -> MeshPhysics)
end
declare MeshPhysics: MeshPhysics_Class

--- USTRUCT(LuauStruct)
--- struct FSEMultiMaterial
declare extern type MeshVisuals with
	mesh: SEMesh
	material: SEMaterial
end

declare extern type MeshVisuals_Class with
	--- Constructor
	new:
		((mesh: SEMesh, material: SEMaterial) -> MeshVisuals)
		& (({mesh: SEMesh?, material: SEMaterial?}) -> MeshVisuals)
end
declare MeshVisuals: MeshVisuals_Class

--- SEMaterial
declare extern type SEMaterial with
	--- [117+] Rest of the Universal Materials
	---  [117] Scraprun Red Grid Fade
	material: uint8
end

declare extern type SEMaterial_Class with
	--- Constructor
	new:
		((material: uint8) -> SEMaterial)
		& (({material: uint8?}) -> SEMaterial)
end
declare SEMaterial: SEMaterial_Class

--- SEMesh
declare extern type SEMesh with
	targetMesh: uint16
	variant: uint8
end

declare extern type SEMesh_Class with
	--- Constructor
	new:
		((targetMesh: uint16, variant: uint8) -> SEMesh)
		& (({targetMesh: uint16?, variant: uint8?}) -> SEMesh)
end
declare SEMesh: SEMesh_Class

--- Sound Info
declare extern type SoundInfo with
	lastPlayed: int32
	timeLastPlayed: float
end

declare extern type SoundInfo_Class with
	--- Constructor
	new:
		((lastPlayed: int32, timeLastPlayed: float) -> SoundInfo)
		& (({lastPlayed: int32?, timeLastPlayed: float?}) -> SoundInfo)
end
declare SoundInfo: SoundInfo_Class

--- TODO: have another version of this that has more decimal precision but is extremely limited in how large it gets (for hands that are always local)
declare extern type ReplicatedTransformData with
	--- Get Rotation
	function getRotation (self): Quat
	--- Get Position
	function getPosition (self): Vector
end

declare extern type ReplicatedTransformData_Class with
end
declare ReplicatedTransformData: ReplicatedTransformData_Class

--- Replay Ball
declare extern type ReplayBall with
	transform: ReplayTransform
	velocity: Vector
	arena: int32
	type: uint8
	size: float
	index: int32
	color1: Color
	color2: Color
	--- To Json
	function toJson (self): String
end

declare extern type ReplayBall_Class with
end
declare ReplayBall: ReplayBall_Class

--- Replay Transform
declare extern type ReplayTransform with
	position: Vector
	rotation: Quat
	--- To Json
	function toJson (self): String
end

declare extern type ReplayTransform_Class with
	--- Constructor
	new:
		((position: Vector, rotation: Quat) -> ReplayTransform)
		& (({position: Vector?, rotation: Quat?}) -> ReplayTransform)
end
declare ReplayTransform: ReplayTransform_Class

--- Used for fields that the client sends up every frame
declare extern type ReplicatedFrequentData with
	root: ReplicatedTransformData
	playerIndex: uint8
	--- Rest of state (todo separate this out)
	leftThrusterActive: bool
	rightThrusterActive: bool
	--- This value is 0 if thrusters are not active, or the result of GetEnergyToForceScalar() rounded up to the nearest
	--- int from the player's boost component. Only 3 bits are kept (values 0 - 3).
	thrusterEnergyToForceScalar: uint8
	isShielding: bool
	isStunned: bool
	isBraking: bool
	isBigBoosting: bool
	leftColliding: bool
	rightColliding: bool
	lowerBodyColliding: bool
	leftSliding: bool
	rightSliding: bool
	leftSlideBrake: bool
	rightSlideBrake: bool
	leftSlidePaddling: bool
	rightSlidePaddling: bool
	bCanHoldBall: bool
	--- TODO: can this actually be an int8? not sure if it will overflow after x tackles
	tackleGeneration: int8
	leftHandPose: uint8
	rightHandPose: uint8
	packedHandSurfaces: uint8
	--- only use the first 4 bits of this, 0-16
	headToFloorDistance: uint16
end

declare extern type ReplicatedFrequentData_Class with
end
declare ReplicatedFrequentData: ReplicatedFrequentData_Class

--- A Camera Transition
declare extern type Transition with
	--- The length in seconds this transition will take to go from start to finish
	length: float
	easeIn: float
	easeOut: float
	startTime: double
	startPosition: Vector
	startRotation: Quat
	startFieldOfView: float
	mode: String
	previousCamera: SpectatorCamera?
end

declare extern type Transition_Class with
	--- Constructor
	new:
		((length: float, easeIn: float, easeOut: float, startTime: double, startPosition: Vector, startRotation: Quat, startFieldOfView: float, mode: String, previousCamera: SpectatorCamera?) -> Transition)
		& (({length: float?, easeIn: float?, easeOut: float?, startTime: double?, startPosition: Vector?, startRotation: Quat?, startFieldOfView: float?, mode: String?, previousCamera: SpectatorCamera??}) -> Transition)
end
declare Transition: Transition_Class

--- A2Tackle Event
declare extern type A2TackleEvent with
	tackler: Actor?
	tacklee: Actor?
	tacklersSpeed: Vector
	tackleesSpeed: Vector
	momentumTransferImpulse: Vector
	pointOfContact: Vector
	bForceRelease: bool
	bFailedTackle: bool
	bLeeching: bool
end

declare extern type A2TackleEvent_Class with
	--- Constructor
	new:
		((tackler: Actor?, tacklee: Actor?, tacklersSpeed: Vector, tackleesSpeed: Vector, momentumTransferImpulse: Vector, pointOfContact: Vector, bForceRelease: bool, bFailedTackle: bool, bLeeching: bool) -> A2TackleEvent)
		& (({tackler: Actor??, tacklee: Actor??, tacklersSpeed: Vector?, tackleesSpeed: Vector?, momentumTransferImpulse: Vector?, pointOfContact: Vector?, bForceRelease: bool?, bFailedTackle: bool?, bLeeching: bool?}) -> A2TackleEvent)
end
declare A2TackleEvent: A2TackleEvent_Class

--- A2Prevent Quest Cheating Params
declare extern type A2PreventQuestCheatingParams with
	grabResponse: A2PreventQuestCheatingGrabResponse
	thrusterResponse: A2PreventQuestCheatingThrusterResponse
end

declare extern type A2PreventQuestCheatingParams_Class with
	--- Constructor
	new:
		((grabResponse: A2PreventQuestCheatingGrabResponse, thrusterResponse: A2PreventQuestCheatingThrusterResponse) -> A2PreventQuestCheatingParams)
		& (({grabResponse: A2PreventQuestCheatingGrabResponse?, thrusterResponse: A2PreventQuestCheatingThrusterResponse?}) -> A2PreventQuestCheatingParams)
end
declare A2PreventQuestCheatingParams: A2PreventQuestCheatingParams_Class

--- Luau Physics Object Data
declare extern type LuauPhysicsObjectData with
	timestamp: double
	teamRecentHit: int32
	teamLastHit: int32
	isHolding: bool
	isLeftHandHeld: bool
	position: Vector
	velocity: Vector
	angVelocity: Vector
	bounces: int32
	hitsCount: int32
	simulationEnabled: bool
	bShouldUpdate: bool
end

declare extern type LuauPhysicsObjectData_Class with
	--- Constructor
	new:
		((timestamp: double, teamRecentHit: int32, teamLastHit: int32, isHolding: bool, isLeftHandHeld: bool, position: Vector, velocity: Vector, angVelocity: Vector, bounces: int32, hitsCount: int32, simulationEnabled: bool, bShouldUpdate: bool) -> LuauPhysicsObjectData)
		& (({timestamp: double?, teamRecentHit: int32?, teamLastHit: int32?, isHolding: bool?, isLeftHandHeld: bool?, position: Vector?, velocity: Vector?, angVelocity: Vector?, bounces: int32?, hitsCount: int32?, simulationEnabled: bool?, bShouldUpdate: bool?}) -> LuauPhysicsObjectData)
end
declare LuauPhysicsObjectData: LuauPhysicsObjectData_Class

--- Ball Spawn Parameters
declare extern type BallSpawnParameters with
	isPersonalBall: bool
	targetPlayerIndex: int32
	position: Vector
	--- The type of the ball to spawn, If blank it will use the default
	type: String
end

declare extern type BallSpawnParameters_Class with
	--- Constructor
	new:
		((isPersonalBall: bool, targetPlayerIndex: int32, position: Vector, type: String) -> BallSpawnParameters)
		& (({isPersonalBall: bool?, targetPlayerIndex: int32?, position: Vector?, type: String?}) -> BallSpawnParameters)
end
declare BallSpawnParameters: BallSpawnParameters_Class

--- Goal Info
declare extern type GoalInfo with
	scoringTeam: int32
	velocity: Vector
	distance: float
	goalPosition: Vector
	playerScored: String
	goalPoints: int32
	bounces: int32
	passes: int32
	playerScoredTeam: int32
	playerScoredID: int32
	timestamp: double
end

declare extern type GoalInfo_Class with
	--- Constructor
	new:
		((scoringTeam: int32, velocity: Vector, distance: float, goalPosition: Vector, playerScored: String, goalPoints: int32, bounces: int32, passes: int32, playerScoredTeam: int32, playerScoredID: int32, timestamp: double) -> GoalInfo)
		& (({scoringTeam: int32?, velocity: Vector?, distance: float?, goalPosition: Vector?, playerScored: String?, goalPoints: int32?, bounces: int32?, passes: int32?, playerScoredTeam: int32?, playerScoredID: int32?, timestamp: double?}) -> GoalInfo)
end
declare GoalInfo: GoalInfo_Class

--- Rotate Cone Params
declare extern type RotateConeParams with
	--- External pivot point to rotate around. If blank, will rotate around the current transform of this actor.
	pivot: ComponentReference<SceneComponent>
	--- Scene under the constrained Primitive, which specifies which point on the Primitive should actually be constrained to the Pivot point. If unset, the origin of the Primitive will be constrained.
	bUseCustomOrigin: bool
	origin: ComponentReference<SceneComponent>
	--- Axis of the cone
	coneAxis: Axis
	--- Degrees allowed to rotate
	degreesOfRotation: float
end

declare extern type RotateConeParams_Class with
	--- Constructor
	new:
		((pivot: ComponentReference<SceneComponent>, bUseCustomOrigin: bool, origin: ComponentReference<SceneComponent>, coneAxis: Axis, degreesOfRotation: float) -> RotateConeParams)
		& (({pivot: ComponentReference<SceneComponent>?, bUseCustomOrigin: bool?, origin: ComponentReference<SceneComponent>?, coneAxis: Axis?, degreesOfRotation: float?}) -> RotateConeParams)
end
declare RotateConeParams: RotateConeParams_Class

--- Rotate Free Params
declare extern type RotateFreeParams with
	--- External pivot point to rotate around. If blank, will rotate around the current transform of this actor.
	pivot: ComponentReference<SceneComponent>
end

declare extern type RotateFreeParams_Class with
	--- Constructor
	new:
		((pivot: ComponentReference<SceneComponent>) -> RotateFreeParams)
		& (({pivot: ComponentReference<SceneComponent>?}) -> RotateFreeParams)
end
declare RotateFreeParams: RotateFreeParams_Class

--- Rotate Two Axis Params
declare extern type RotateTwoAxisParams with
	--- External pivot point to rotate around. If blank, will rotate around the current transform of this actor.
	pivot: ComponentReference<SceneComponent>
	--- Scene under the constrained Primitive, which specifies which point on the Primitive should actually be constrained to the Pivot point. If unset, the origin of the Primitive will be constrained.
	bUseCustomOrigin: bool
	origin: ComponentReference<SceneComponent>
	--- First axis to rotate around, in pivot space.
	firstAxis: Axis
	bFirstAxisUseAsymetricalRotation: bool
	--- Degrees first axis allowed to rotate, measured as an arc/field-of-view
	firstAxisDegreesOfRotation: float
	firstAxisMinimumDegreesOfRotation: float
	firstAxisMaximumDegreesOfRotation: float
	--- Second axis to rotate around, in pivot space.
	secondAxis: Axis
	bSecondAxisUseAsymetricalRotation: bool
	--- Degrees second axis allowed to rotate, measured as an arc/field-of-view
	secondAxisDegreesOfRotation: float
	secondAxisMinimumDegreesOfRotation: float
	secondAxisMaximumDegreesOfRotation: float
end

declare extern type RotateTwoAxisParams_Class with
	--- Constructor
	new:
		((pivot: ComponentReference<SceneComponent>, bUseCustomOrigin: bool, origin: ComponentReference<SceneComponent>, firstAxis: Axis, bFirstAxisUseAsymetricalRotation: bool, firstAxisDegreesOfRotation: float, firstAxisMinimumDegreesOfRotation: float, firstAxisMaximumDegreesOfRotation: float, secondAxis: Axis, bSecondAxisUseAsymetricalRotation: bool, secondAxisDegreesOfRotation: float, secondAxisMinimumDegreesOfRotation: float, secondAxisMaximumDegreesOfRotation: float) -> RotateTwoAxisParams)
		& (({pivot: ComponentReference<SceneComponent>?, bUseCustomOrigin: bool?, origin: ComponentReference<SceneComponent>?, firstAxis: Axis?, bFirstAxisUseAsymetricalRotation: bool?, firstAxisDegreesOfRotation: float?, firstAxisMinimumDegreesOfRotation: float?, firstAxisMaximumDegreesOfRotation: float?, secondAxis: Axis?, bSecondAxisUseAsymetricalRotation: bool?, secondAxisDegreesOfRotation: float?, secondAxisMinimumDegreesOfRotation: float?, secondAxisMaximumDegreesOfRotation: float?}) -> RotateTwoAxisParams)
end
declare RotateTwoAxisParams: RotateTwoAxisParams_Class

--- Rotate One Axis Params
declare extern type RotateOneAxisParams with
	--- External pivot point to rotate around. If blank, will rotate around the current transform of this actor.
	pivot: ComponentReference<SceneComponent>
	--- Scene under the constrained Primitive, which specifies which point on the Primitive should actually be constrained to the Pivot point. If unset, the origin of the Primitive will be constrained.
	bUseCustomOrigin: bool
	origin: ComponentReference<SceneComponent>
	--- Axis to rotate around, in pivot space.
	axis: Axis
	bUseAsymetricalRotation: bool
	--- Degrees allowed to rotate, measured as an arc/field-of-view
	degreesOfRotation: float
	minimumDegreesOfRotation: float
	maximumDegreesOfRotation: float
	--- Defines how the Grabbable will rotate to follow the grabbing hand.
	handFollowType: GrabbableHandFollow
end

declare extern type RotateOneAxisParams_Class with
	--- Constructor
	new:
		((pivot: ComponentReference<SceneComponent>, bUseCustomOrigin: bool, origin: ComponentReference<SceneComponent>, axis: Axis, bUseAsymetricalRotation: bool, degreesOfRotation: float, minimumDegreesOfRotation: float, maximumDegreesOfRotation: float, handFollowType: GrabbableHandFollow) -> RotateOneAxisParams)
		& (({pivot: ComponentReference<SceneComponent>?, bUseCustomOrigin: bool?, origin: ComponentReference<SceneComponent>?, axis: Axis?, bUseAsymetricalRotation: bool?, degreesOfRotation: float?, minimumDegreesOfRotation: float?, maximumDegreesOfRotation: float?, handFollowType: GrabbableHandFollow?}) -> RotateOneAxisParams)
end
declare RotateOneAxisParams: RotateOneAxisParams_Class

--- Translate Two Axis Params
declare extern type TranslateTwoAxisParams with
	--- Top-left of rectangle to constrain motion to. Right axis of this component defines top edge of rectangle.
	topLeft: ComponentReference<SceneComponent>
	--- Bottom-Right of rectangle to constrain motion to. Orientation not used.
	bottomRight: ComponentReference<SceneComponent>
	--- Scene under the constrained Primitive, which specifies which point on the Primitive should actually be constrained to the line. If unset, the origin of the Primitive will be constrained.
	bUseCustomOrigin: bool
	origin: ComponentReference<SceneComponent>
end

declare extern type TranslateTwoAxisParams_Class with
	--- Constructor
	new:
		((topLeft: ComponentReference<SceneComponent>, bottomRight: ComponentReference<SceneComponent>, bUseCustomOrigin: bool, origin: ComponentReference<SceneComponent>) -> TranslateTwoAxisParams)
		& (({topLeft: ComponentReference<SceneComponent>?, bottomRight: ComponentReference<SceneComponent>?, bUseCustomOrigin: bool?, origin: ComponentReference<SceneComponent>?}) -> TranslateTwoAxisParams)
end
declare TranslateTwoAxisParams: TranslateTwoAxisParams_Class

--- Translate One Axis Params
declare extern type TranslateOneAxisParams with
	from: ComponentReference<SceneComponent>
	to: ComponentReference<SceneComponent>
	--- Scene under the constrained Primitive, which specifies which point on the Primitive should actually be constrained to the line. If unset, the origin of the Primitive will be constrained.
	bUseCustomOrigin: bool
	origin: ComponentReference<SceneComponent>
end

declare extern type TranslateOneAxisParams_Class with
	--- Constructor
	new:
		((from: ComponentReference<SceneComponent>, to: ComponentReference<SceneComponent>, bUseCustomOrigin: bool, origin: ComponentReference<SceneComponent>) -> TranslateOneAxisParams)
		& (({from: ComponentReference<SceneComponent>?, to: ComponentReference<SceneComponent>?, bUseCustomOrigin: bool?, origin: ComponentReference<SceneComponent>?}) -> TranslateOneAxisParams)
end
declare TranslateOneAxisParams: TranslateOneAxisParams_Class

--- Tiered Course Reward
declare extern type TieredCourseReward with
	targetQuest: ProgressionQuestReference
	completionTime: float
end

declare extern type TieredCourseReward_Class with
	--- Constructor
	new:
		((targetQuest: ProgressionQuestReference, completionTime: float) -> TieredCourseReward)
		& (({targetQuest: ProgressionQuestReference?, completionTime: float?}) -> TieredCourseReward)
end
declare TieredCourseReward: TieredCourseReward_Class

--- Spectator Gamemode Slot Info
declare extern type SpectatorGamemodeSlotInfo with
	slotId: String
	position: Vector
	rotation: Quat
	features: Array<String>
end

declare extern type SpectatorGamemodeSlotInfo_Class with
	--- Constructor
	new:
		((slotId: String, position: Vector, rotation: Quat, features: Array<String>) -> SpectatorGamemodeSlotInfo)
		& (({slotId: String?, position: Vector?, rotation: Quat?, features: Array<String>?}) -> SpectatorGamemodeSlotInfo)
end
declare SpectatorGamemodeSlotInfo: SpectatorGamemodeSlotInfo_Class

--- Cell Style
declare extern type CellStyle with
	backgroundColor: LinearColor
	textColor: LinearColor
	defaultText: String
	textJustification: TextJustify
end

declare extern type CellStyle_Class with
	--- Constructor
	new:
		((set_BackgroundColor: bool, backgroundColor: LinearColor, set_TextColor: bool, textColor: LinearColor, set_DefaultText: bool, defaultText: String, set_TextJustification: bool, textJustification: TextJustify) -> CellStyle)
		& (({set_BackgroundColor: bool?, backgroundColor: LinearColor?, set_TextColor: bool?, textColor: LinearColor?, set_DefaultText: bool?, defaultText: String?, set_TextJustification: bool?, textJustification: TextJustify?}) -> CellStyle)
end
declare CellStyle: CellStyle_Class

--- Style Over Range
declare extern type StyleOverRange with
	style: CellStyle
	startRow: int32
	startCol: int32
	endRow: int32
	endCol: int32
end

declare extern type StyleOverRange_Class with
	--- Constructor
	new:
		((style: CellStyle, startRow: int32, startCol: int32, endRow: int32, endCol: int32) -> StyleOverRange)
		& (({style: CellStyle?, startRow: int32?, startCol: int32?, endRow: int32?, endCol: int32?}) -> StyleOverRange)
end
declare StyleOverRange: StyleOverRange_Class

--- Replay Cosmetic Material Metadata
declare extern type ReplayCosmeticMaterialMetadata with
	baseColor: LinearColor
	maskColor1: LinearColor
	maskColor2: LinearColor
	maskColor3: LinearColor
	maskAtlasUVOffsets: Vector2
	logoAtlasUVOffsets: Vector2
end

declare extern type ReplayCosmeticMaterialMetadata_Class with
	--- Constructor
	new:
		((baseColor: LinearColor, maskColor1: LinearColor, maskColor2: LinearColor, maskColor3: LinearColor, maskAtlasUVOffsets: Vector2, logoAtlasUVOffsets: Vector2) -> ReplayCosmeticMaterialMetadata)
		& (({baseColor: LinearColor?, maskColor1: LinearColor?, maskColor2: LinearColor?, maskColor3: LinearColor?, maskAtlasUVOffsets: Vector2?, logoAtlasUVOffsets: Vector2?}) -> ReplayCosmeticMaterialMetadata)
end
declare ReplayCosmeticMaterialMetadata: ReplayCosmeticMaterialMetadata_Class

--- Replay Player Info
declare extern type ReplayPlayerInfo with
	playerId: int32
	playerName: String
end

declare extern type ReplayPlayerInfo_Class with
	--- Constructor
	new:
		((playerId: int32, playerName: String) -> ReplayPlayerInfo)
		& (({playerId: int32?, playerName: String?}) -> ReplayPlayerInfo)
end
declare ReplayPlayerInfo: ReplayPlayerInfo_Class

--- Readable from the header and caboose without loading the body
declare extern type ReplayFileMetadata with
	mapName: String
	players: Array<ReplayPlayerInfo>
	durationSeconds: float
	frameCount: int32
	startTime: DateTime
	--- From the file header, not the metadata proto
	gameVersion: int32
	--- One quantization step: cm for positions, degrees for rotations. 0 = missing stamp
	positionPrecision: double
	rotationPrecision: double
end

declare extern type ReplayFileMetadata_Class with
	--- Constructor
	new:
		((mapName: String, players: Array<ReplayPlayerInfo>, durationSeconds: float, frameCount: int32, startTime: DateTime, gameVersion: int32, positionPrecision: double, rotationPrecision: double) -> ReplayFileMetadata)
		& (({mapName: String?, players: Array<ReplayPlayerInfo>?, durationSeconds: float?, frameCount: int32?, startTime: DateTime?, gameVersion: int32?, positionPrecision: double?, rotationPrecision: double?}) -> ReplayFileMetadata)
end
declare ReplayFileMetadata: ReplayFileMetadata_Class

--- The container for serializing a frame in a replay file.
declare extern type ReplayFrame with
	--- Not serialized, used to mark interpolated frames
	interpolated: bool
	--- version of 0 means this frame has no real data
	replayVersion: uint8
	time: DateTime
	gameVersion: uint32
	--- Array of all players in the game
	players: Array<ReplayPlayer>
	--- Array of all spectators in the game
	spectators: Array<ReplaySpectator>
	--- Array of all balls in the game
	balls: Array<ReplayBall>
	worldTime: float
	--- The name of the map this frame was recorded on
	mapName: String
	--- To Json
	function toJson (self): String
	--- Get Player by Name
	function getPlayerByName (self, name: String): Ref
	--- Get Player by Id
	function getPlayerById (self, index: int32): Ref
	--- Get Local Player
	function getLocalPlayer (self): Ref
end

declare extern type ReplayFrame_Class with
	--- Constructor
	new:
		((interpolated: bool, replayVersion: uint8, time: DateTime, gameVersion: uint32, players: Array<ReplayPlayer>, spectators: Array<ReplaySpectator>, balls: Array<ReplayBall>, worldTime: float, mapName: String) -> ReplayFrame)
		& (({interpolated: bool?, replayVersion: uint8?, time: DateTime?, gameVersion: uint32?, players: Array<ReplayPlayer>?, spectators: Array<ReplaySpectator>?, balls: Array<ReplayBall>?, worldTime: float?, mapName: String?}) -> ReplayFrame)
end
declare ReplayFrame: ReplayFrame_Class

--- Replay Spectator
declare extern type ReplaySpectator with
	--- Arbitrary id for the player, given by the server when they join
	playerId: int32
	playerName: String
	--- Is this player our own player?
	isLocalPlayer: bool
	ping: uint8
	--- Pos/rot of the spectator
	transform: ReplayTransform
	--- To Json
	function toJson (self): String
end

declare extern type ReplaySpectator_Class with
	--- Constructor
	new:
		((playerId: int32, playerName: String, isLocalPlayer: bool, ping: uint8, transform: ReplayTransform) -> ReplaySpectator)
		& (({playerId: int32?, playerName: String?, isLocalPlayer: bool?, ping: uint8?, transform: ReplayTransform?}) -> ReplaySpectator)
end
declare ReplaySpectator: ReplaySpectator_Class

--- Replay Player
declare extern type ReplayPlayer with
	--- Unique ID for the player. This is unique within a server, but does not identify this player across servers.
	playerId: int32
	--- The name of the player
	playerName: String
	--- Is this player our own player?
	isLocalPlayer: bool
	--- Transform of the player's rig
	root: ReplayTransform
	--- Transform of the player's camera position
	head: ReplayTransform
	--- Transform of the player's left hand
	leftHand: ReplayTransform
	--- Transform of the player's right hand
	rightHand: ReplayTransform
	--- Velocity of the player's rig
	velocity: Vector
	--- True if using the left hand thruster
	leftThrusterActive: bool
	--- True if using the right hand thruster
	rightThrusterActive: bool
	isBraking: bool
	isBigBoosting: bool
	teamIndex: int32
	playerColor: ReplayTeamColor
	leftClimbing: bool
	rightClimbing: bool
	leftColliding: bool
	rightColliding: bool
	leftSliding: bool
	rightSliding: bool
	leftHandPosebits: uint8
	rightHandPosebits: uint8
	localClimbOffset: Vector
	grabbedByAnotherPlayerCounter: int32
	cosmeticMeshMetadataName: String
	cosmeticMaterialMetadata: ReplayCosmeticMaterialMetadata
	equippedItems: Array<Name>
	roleColor: Color
	partyId: int32
	headToFloorDistance: uint16
	--- To Json
	function toJson (self): String
end

declare extern type ReplayPlayer_Class with
end
declare ReplayPlayer: ReplayPlayer_Class

--- Replay Team Color
declare extern type ReplayTeamColor with
	primary: Color
	secondary: Color
	teamLogoIndex: int32
	teamName: Name
	teamRowId: Name
end

declare extern type ReplayTeamColor_Class with
	--- Constructor
	new:
		((primary: Color, secondary: Color, teamLogoIndex: int32, teamName: Name, teamRowId: Name) -> ReplayTeamColor)
		& (({primary: Color?, secondary: Color?, teamLogoIndex: int32?, teamName: Name?, teamRowId: Name?}) -> ReplayTeamColor)
end
declare ReplayTeamColor: ReplayTeamColor_Class

--- Replay Game State
declare extern type ReplayGameState with
	team1Score: int32
	team2Score: int32
	gameClock: float
end

declare extern type ReplayGameState_Class with
	--- Constructor
	new:
		((team1Score: int32, team2Score: int32, gameClock: float) -> ReplayGameState)
		& (({team1Score: int32?, team2Score: int32?, gameClock: float?}) -> ReplayGameState)
end
declare ReplayGameState: ReplayGameState_Class

--- Course Data
declare extern type CourseData with
	completionWeight: float
end

declare extern type CourseData_Class with
	--- Constructor
	new:
		((completionWeight: float) -> CourseData)
		& (({completionWeight: float?}) -> CourseData)
end
declare CourseData: CourseData_Class

--- Full Course Data
declare extern type FullCourseData with
	courses: Array<CourseData>
end

declare extern type FullCourseData_Class with
	--- Constructor
	new:
		((courses: Array<CourseData>) -> FullCourseData)
		& (({courses: Array<CourseData>?}) -> FullCourseData)
end
declare FullCourseData: FullCourseData_Class

--- Full Course Entry Data
declare extern type FullCourseEntryData with
end

declare extern type FullCourseEntryData_Class with
	--- Constructor
	new:
		(() -> FullCourseEntryData)
		& (({}) -> FullCourseEntryData)
end
declare FullCourseEntryData: FullCourseEntryData_Class

--- Layout Gap
declare extern type LayoutGap with
	targetIndex: int32
	gap: float
end

declare extern type LayoutGap_Class with
	--- Constructor
	new:
		((targetIndex: int32, gap: float) -> LayoutGap)
		& (({targetIndex: int32?, gap: float?}) -> LayoutGap)
end
declare LayoutGap: LayoutGap_Class

--- Layout Settings
declare extern type LayoutSettings with
	numColumns: int32
	numRows: int32
	columnFill: Array<float>
	defaultColumnFill: float
	rowFill: Array<float>
	defaultRowFill: float
	columnWidthOverride: Array<float>
	rowHeightOverride: Array<float>
	columnGaps: Array<LayoutGap>
	rowGaps: Array<LayoutGap>
end

declare extern type LayoutSettings_Class with
	--- Constructor
	new:
		((numColumns: int32, numRows: int32, columnFill: Array<float>, defaultColumnFill: float, rowFill: Array<float>, defaultRowFill: float, columnWidthOverride: Array<float>, rowHeightOverride: Array<float>, columnGaps: Array<LayoutGap>, rowGaps: Array<LayoutGap>) -> LayoutSettings)
		& (({numColumns: int32?, numRows: int32?, columnFill: Array<float>?, defaultColumnFill: float?, rowFill: Array<float>?, defaultRowFill: float?, columnWidthOverride: Array<float>?, rowHeightOverride: Array<float>?, columnGaps: Array<LayoutGap>?, rowGaps: Array<LayoutGap>?}) -> LayoutSettings)
end
declare LayoutSettings: LayoutSettings_Class

--- Ray Hit
declare extern type RayHit with
	successful: bool
	position: Vector
	normal: Vector
end

declare extern type RayHit_Class with
	--- Constructor
	new:
		((successful: bool, position: Vector, normal: Vector) -> RayHit)
		& (({successful: bool?, position: Vector?, normal: Vector?}) -> RayHit)
end
declare RayHit: RayHit_Class

--- Scraprun Stats
declare extern type ScraprunStats with
	runners: Array<int32>
	scrappers: Array<int32>
	winningRunners: Array<int32>
	checkpointOneOpener: int32
	checkpointTwoOpener: int32
	--- 0 - Runners, 1 - Scrappers
	winningTeam: int32
	trapsRemaining: int32
end

declare extern type ScraprunStats_Class with
	--- Constructor
	new:
		((runners: Array<int32>, scrappers: Array<int32>, winningRunners: Array<int32>, checkpointOneOpener: int32, checkpointTwoOpener: int32, winningTeam: int32, trapsRemaining: int32) -> ScraprunStats)
		& (({runners: Array<int32>?, scrappers: Array<int32>?, winningRunners: Array<int32>?, checkpointOneOpener: int32?, checkpointTwoOpener: int32?, winningTeam: int32?, trapsRemaining: int32?}) -> ScraprunStats)
end
declare ScraprunStats: ScraprunStats_Class

--- Test Spec Struct
declare extern type TestSpecStruct with
	emote: SpectatorEmote
end

declare extern type TestSpecStruct_Class with
	--- Constructor
	new:
		((emote: SpectatorEmote) -> TestSpecStruct)
		& (({emote: SpectatorEmote?}) -> TestSpecStruct)
end
declare TestSpecStruct: TestSpecStruct_Class

--- Spectator Gamemode Player
declare extern type SpectatorGamemodePlayer with
	playerId: int32
	playerName: String
	position: Vector
end

declare extern type SpectatorGamemodePlayer_Class with
	--- Constructor
	new:
		((playerId: int32, playerName: String, position: Vector) -> SpectatorGamemodePlayer)
		& (({playerId: int32?, playerName: String?, position: Vector?}) -> SpectatorGamemodePlayer)
end
declare SpectatorGamemodePlayer: SpectatorGamemodePlayer_Class

--- Spectator Gamemode Team Data
declare extern type SpectatorGamemodeTeamData with
	score: float
	roundsWon: int32
	players: Array<SpectatorGamemodePlayer>
	teamColor: TeamColor
end

declare extern type SpectatorGamemodeTeamData_Class with
	--- Constructor
	new:
		((score: float, roundsWon: int32, players: Array<SpectatorGamemodePlayer>, teamColor: TeamColor) -> SpectatorGamemodeTeamData)
		& (({score: float?, roundsWon: int32?, players: Array<SpectatorGamemodePlayer>?, teamColor: TeamColor?}) -> SpectatorGamemodeTeamData)
end
declare SpectatorGamemodeTeamData: SpectatorGamemodeTeamData_Class

--- Spectator Gamemode Data
declare extern type SpectatorGamemodeData with
	slotId: String
	timeSeconds: float
	secondaryTimeSeconds: float
	isGameRunning: bool
	totalRounds: int32
	useBestOf: bool
	teams: Array<SpectatorGamemodeTeamData>
end

declare extern type SpectatorGamemodeData_Class with
	--- Constructor
	new:
		((slotId: String, timeSeconds: float, secondaryTimeSeconds: float, isGameRunning: bool, totalRounds: int32, useBestOf: bool, teams: Array<SpectatorGamemodeTeamData>) -> SpectatorGamemodeData)
		& (({slotId: String?, timeSeconds: float?, secondaryTimeSeconds: float?, isGameRunning: bool?, totalRounds: int32?, useBestOf: bool?, teams: Array<SpectatorGamemodeTeamData>?}) -> SpectatorGamemodeData)
end
declare SpectatorGamemodeData: SpectatorGamemodeData_Class

--- Text Properties
declare extern type TextProperties with
	text: String
	color: LinearColor
	maxDrawDistance: float
end

declare extern type TextProperties_Class with
	--- Constructor
	new:
		((text: String, color: LinearColor, maxDrawDistance: float) -> TextProperties)
		& (({text: String?, color: LinearColor?, maxDrawDistance: float?}) -> TextProperties)
end
declare TextProperties: TextProperties_Class











export type Array<T> = {T}
export type Status = "pending" | "fulfilled" | "rejected"

export type Promise<T = any, E = any> = {
	timeout: (self: Promise<T, E>, ms: int) -> Promise<T, E>,
	getStatus: (self: Promise<T, E>) -> Status,
	finally: (self: Promise<T, E>, fn: () -> ()) -> Promise<T, E>,
   
	andThen: <U, UE>(self: Promise<T, E>, success: (((T) -> U) | (T) -> ()), failure: ((E) -> UE)?) -> Promise<T, E>,
	andThenCall: <U>(self: Promise<T, E>, callback: (T) -> any) -> Promise<T, E>,
	andThenReturn: <U>(self: Promise<T, E>, callback: (T) -> U) -> Promise<T, E>,
	
	tap: (self: Promise<T, E>, fn: (T) -> ()) -> Promise<T, E>,
	cancel: (self: Promise<T, E>) -> (),
	finally: (self: Promise<T, E>, finallyHandler: (status: Status) -> any) -> Promise<T, E>,
	finallyCall: (self: Promise<T, E>, fn: () -> ()) -> Promise<T, E>,
	
	now: (self: Promise<T, E>, rejectionValue: any?) -> Promise<T, E>,
	retry: <P>(self: Promise<T, E>, callback: (P) -> Promise<T, E>, times: number, P) -> Promise<T, E>,
	retryWithDelay: <P>(self: Promise<T, E>, callback: (P) -> Promise<T, E>, times: number, delay: number, P) -> Promise<T, E>,
	catch: <UE>(self: Promise<T, E>, failure: (E) -> UE) -> Promise<T, E>,
	finallyReturn: <U>(self: Promise<T, E>, callback: () -> U) -> Promise<T, E>,
	
	awaitStatus: (self: Promise<T, E>, status: Status) -> (Status, T),
	await: (self: Promise<T, E>) -> (boolean, T),
	expect: (self: Promise<T, E>) -> T,
	onUnhandledRejection: (self: Promise<T, E>, callback: (promise: Promise<T, E>, reason: any) -> ()) -> (() -> ()),
}
declare Promise: {
	new: <R, E>((resolve: (R) -> (), reject: (E) -> ()) -> ()) -> Promise<R, E>,
	resolve: <T>(value: T) -> Promise<T>,
	reject: <T>(value: T) -> Promise<nil, T>,
	try: <T, A...>(fn: () -> T, A...) -> Promise<T>,
	all: <T>(promises: Array<Promise<T>>) -> Promise<Array<T>>,
	fold: <T, A...>(promises: Array<Promise<T>>, fn: (Array<T>) -> T, A...) -> Promise<T>,
	some: <T>(promises: Array<Promise<T>>, count: int) -> Promise<Array<T>>,
	any: <T>(promises: Array<Promise<T>>) -> Promise<T>,
	allSettled: <T>(promises: Array<Promise<T>>) -> Promise<Array<{status: " fulfilled ", value: T} | {status: " rejected ", reason: any}>>,
	race: <T>(promises: Array<Promise<T>>) -> Promise<T>,
	each: <T, U>(promises: Array<Promise<T> | T>, fn: (T) -> U | Promise<U>) -> Promise<Array<U>>,
	is: (value: any) -> boolean,
	promisify: <T>(fn: (...any) -> T) -> (...any) -> Promise<T>,
	delay: (ms: int) -> Promise<{}>,
}

export type ComponentReference<T> = T
