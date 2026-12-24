package com.civilcraft.world.labs;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
import com.civilcraft.vfx.Scene;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyAccess;
import com.civilcraft.world.copies.Trips;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.StructureSpec;
import com.civilcraft.world.warp.Warp;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Every doorway: in the labs, in the ring halls of lab cities, at bases where a desk was carried and the one in the Capitol. They
 * are rebuilt by hand with parts used close by, started from the desk and walked through once a copy is dialled. A running doorway
 * pulls at the ground round it like any open tunnel.
 */
public final class Doors {
	static final class Data {
		List<Door> doors = new ArrayList<>();
	}

	/** The spec whose markers a doorway built from nothing borrows. */
	static final String TEMPLATE = "lab_wreck_a";
	static final double SHOW_RANGE = 72;
	/** How close the part has to be used to where it goes. */
	static final double REACH = 10;
	/** How far a desk looks for a doorway that has lost its own. */
	static final double RESEAT = 3;
	/** No two doorways closer than this. */
	static final double SPACING = 40;

	private static final JsonStore<Data> STORE = JsonStore.open("lab_doors.json", Data.class, Data::new);
	private static final Map<String, Scene> SCENES = new HashMap<>();
	private static final Map<String, Set<UUID>> BESIDE = new HashMap<>();
	private static final Map<String, Map<Long, String>> PARTS = new HashMap<>();
	private static final Set<String> STARTING = new HashSet<>();
	private static final List<PartHook> HOOKS = new ArrayList<>();

	/** Gets a part before the doorway does. It answers true when it used the part, so the nearest doorway leaves it alone. */
	public interface PartHook {
		boolean used(ServerPlayer player, String partId);
	}

	private Doors() {
	}

	/** Lets something else, such as the tutorial's practice ring, take a part a player uses before any doorway does. */
	public static void onPartUsed(PartHook hook) {
		HOOKS.add(hook);
	}

	public static void init() {
		Desk.init();
		Protection.addRule(Protection.FIRST - 90, query -> switch (query.action()) {
			case BREAK, EXPLOSION, MACHINE -> isPart(query.level(), query.pos()) ? Protection.Verdict.deny("&cThat is part of a doorway.") : Protection.Verdict.PASS;
			default -> Protection.Verdict.PASS;
		});
		UseItemCallback.EVENT.register((player, level, hand) -> player instanceof ServerPlayer sp && hand == InteractionHand.MAIN_HAND ? use(sp) : InteractionResult.PASS);
		Warp.register((level, pos) -> DoorWarp.at(openIn(level), pos.x, pos.z));
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			index();
			Tasks.every(2, Doors::tick);
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			SCENES.values().forEach(Scene::stop);
			SCENES.clear();
			BESIDE.clear();
			PARTS.clear();
			STARTING.clear();
		});
	}

	// the record

	public static List<Door> all() {
		return List.copyOf(STORE.get().doors);
	}

	static void changed(Door door) {
		STORE.markDirty();
		index();
		redraw(door);
	}

	static @Nullable ServerLevel level(Door door) {
		Identifier id = Identifier.tryParse(door.dimension);
		return id == null ? null : Tasks.server().getLevel(ResourceKey.create(Registries.DIMENSION, id));
	}

	/**
	 * Sets up a doorway from the markers of a spec that stands with its corner at {@code x, y, z} turned {@code rotation} quarter
	 * turns, the way {@code Placer} put it down, and bolts a desk beside it. {@code only} fixes the copies it may dial, by label, or
	 * is null for whatever is on the user's file. Asking twice for the same place gives the same doorway.
	 */
	public static @Nullable Door place(ServerLevel level, String spec, int x, int y, int z, int rotation, @Nullable List<String> only) {
		String dimension = level.dimension().identifier().toString();
		for (Door door : STORE.get().doors) {
			if (door.dimension.equals(dimension) && door.spec.equals(spec) && door.x == x && door.y == y && door.z == z) {
				return door;
			}
		}
		Door door = new Door();
		door.id = UUID.randomUUID().toString().substring(0, 8);
		door.dimension = dimension;
		door.spec = spec;
		door.x = x;
		door.y = y;
		door.z = z;
		door.rotation = rotation & 3;
		door.only = only == null ? null : List.copyOf(only);
		if (door.markers() == null) {
			return null;
		}
		STORE.get().doors.add(door);
		Desk.bolt(level, door, null);
		changed(door);
		return door;
	}

	/** The doorway built from {@code spec} in this world, or null. */
	public static @Nullable Door of(ServerLevel level, String spec) {
		String dimension = level.dimension().identifier().toString();
		for (Door door : STORE.get().doors) {
			if (door.dimension.equals(dimension) && door.spec.equals(spec)) {
				return door;
			}
		}
		return null;
	}

	/** Takes away every doorway built from {@code spec} in this world with its desk, so that a rebuilt site can lay a new one. */
	public static void discard(ServerLevel level, String spec) {
		String dimension = level.dimension().identifier().toString();
		for (Door door : List.copyOf(STORE.get().doors)) {
			if (!door.dimension.equals(dimension) || !door.spec.equals(spec)) {
				continue;
			}
			if (door.markers() != null) {
				com.civilcraft.world.station.Station desk = com.civilcraft.world.station.Stations.at(level, door.desk());
				if (desk != null) {
					com.civilcraft.world.station.Stations.remove(desk);
				}
			}
			STORE.get().doors.remove(door);
			STARTING.remove(door.id);
			BESIDE.remove(door.id);
			redraw(door);
		}
		STORE.markDirty();
		index();
	}

	/** Whether a doorway is built, started and has its desk. */
	public static boolean runs(ServerLevel level, Door door) {
		return running(level, door);
	}

	/** Whether somebody who walks into this doorway is taken through: it runs, it is set for a copy and the labs are on. */
	public static boolean carries(ServerLevel level, Door door) {
		return com.civilcraft.core.config.Config.get().labs && door.dialled != null && Copies.byLabel(door.dialled) != null && running(level, door);
	}

	/**
	 * Puts in every part a doorway lacks and starts it up, with the same show as a start from the desk, then dials the one copy it may
	 * dial. Mending a doorway that is mended already changes nothing, except that one somebody hung up is dialled again. True when it
	 * runs or is about to.
	 */
	public static boolean mend(ServerLevel level, Door door) {
		if (door.markers() == null) {
			return false;
		}
		if (STARTING.contains(door.id)) {
			return true;
		}
		if (running(level, door)) {
			Copy only = door.dialled != null || door.only == null || door.only.isEmpty() ? null : Copies.byLabel(door.only.getFirst());
			if (only != null) {
				open(level, door, only);
				changed(door);
			}
			return true;
		}
		Vec3 from = door.film();
		for (int guard = 0; guard < 200; guard++) {
			Parts.Step next = Parts.open(progress(level, door)).stream().filter(step -> step != Parts.Step.START).findFirst().orElse(null);
			if (next == null) {
				break;
			}
			Fitting.fit(level, door, next, from);
		}
		changed(door);
		if (!Parts.ready(progress(level, door))) {
			return false;
		}
		STARTING.add(door.id);
		DoorLook.startUp(level, door, () -> {
			STARTING.remove(door.id);
			door.started = true;
			Copy copy = door.only == null || door.only.isEmpty() ? null : Copies.byLabel(door.only.getFirst());
			if (copy != null) {
				open(level, door, copy);
			}
			changed(door);
		});
		return true;
	}

	/** Where somebody's carried desk would put a doorway built from nothing, with the desk on {@code at} facing {@code facing}. */
	static Door planned(ServerLevel level, BlockPos at, Direction facing) {
		Door door = new Door();
		door.id = UUID.randomUUID().toString().substring(0, 8);
		door.dimension = level.dimension().identifier().toString();
		door.spec = TEMPLATE;
		door.fromNothing = true;
		door.rotation = switch (facing) {
			case EAST -> 1;
			case SOUTH -> 2;
			case WEST -> 3;
			default -> 0;
		};
		StructureSpec spec = StructureSpec.load(TEMPLATE);
		DoorMarkers markers = DoorMarkers.parse(spec.markers());
		int[] desk = markers.desk();
		int[] turned = Placer.turn(spec.sizeX(), spec.sizeZ(), door.rotation, desk[0], desk[2]);
		door.x = at.getX() - turned[0];
		door.y = at.getY() - desk[1];
		door.z = at.getZ() - turned[1];
		return door;
	}

	/** Why a desk cannot start a doorway here, or null when it can. */
	static @Nullable String refusal(ServerPlayer player, ServerLevel level, Door door) {
		if (level != Tasks.server().overworld()) {
			return "A desk only works in the first copy.";
		}
		if (Capitol.contains(level, door.desk())) {
			return "The site will not have a doorway built here.";
		}
		for (Door other : STORE.get().doors) {
			if (other.dimension.equals(door.dimension) && other.markers() != null && other.film().distanceTo(door.film()) < SPACING) {
				return "Another doorway stands too close.";
			}
		}
		List<BlockPos> clear = new ArrayList<>();
		for (int n = 1; n <= DoorMarkers.SEGMENTS; n++) {
			clear.addAll(door.segmentCells(n));
		}
		for (int n = 1; n <= DoorMarkers.LEAVES; n++) {
			clear.addAll(door.leafCells(n));
		}
		door.bedCells().forEach(cell -> clear.add(cell.above()));
		clear.add(door.powerPoint());
		for (BlockPos pos : clear) {
			BlockState state = level.getBlockState(pos);
			if (!state.canBeReplaced() || !level.isLoaded(pos) || !Protection.allow(player, Protection.Action.PLACE, pos)) {
				return "There is no room for its ring in front of it.";
			}
		}
		List<BlockPos> floor = new ArrayList<>(door.coolantCells());
		floor.addAll(door.cableCells());
		floor.addAll(door.bedCells());
		for (BlockPos pos : floor) {
			if (level.getBlockEntity(pos) != null || !Protection.allow(player, Protection.Action.BREAK, pos)) {
				return "Something is in the way of its cable and coolant.";
			}
		}
		return null;
	}

	static void add(Door door) {
		STORE.get().doors.add(door);
		changed(door);
	}

	static @Nullable Door byDesk(ServerLevel level, BlockPos pos) {
		String dimension = level.dimension().identifier().toString();
		for (Door door : STORE.get().doors) {
			if (door.dimension.equals(dimension) && door.markers() != null && door.desk().equals(pos)) {
				return door;
			}
		}
		return null;
	}

	/** A doorway near {@code pos} whose desk has been taken away, so a carried desk goes back in its place. */
	static @Nullable Door withoutDesk(ServerLevel level, BlockPos pos) {
		String dimension = level.dimension().identifier().toString();
		for (Door door : STORE.get().doors) {
			if (door.dimension.equals(dimension) && door.markers() != null && door.desk().closerThan(pos, RESEAT) && !Desk.present(level, door)) {
				return door;
			}
		}
		return null;
	}

	static Parts.Progress progress(ServerLevel level, Door door) {
		return door.progress(Desk.present(level, door));
	}

	static boolean running(ServerLevel level, Door door) {
		return door.markers() != null && Parts.running(progress(level, door));
	}

	/** The middle of every running doorway in a world, for warp and the finders. */
	public static List<Vec3> openIn(ServerLevel level) {
		String dimension = level.dimension().identifier().toString();
		List<Vec3> open = new ArrayList<>();
		for (Door door : STORE.get().doors) {
			if (door.dimension.equals(dimension) && door.started && running(level, door)) {
				open.add(door.film());
			}
		}
		return open;
	}

	// what is protected

	private static void index() {
		PARTS.clear();
		for (Door door : STORE.get().doors) {
			if (door.markers() == null) {
				continue;
			}
			Map<Long, String> cells = PARTS.computeIfAbsent(door.dimension, key -> new HashMap<>());
			List<BlockPos> parts = new ArrayList<>();
			for (int n = 1; n <= DoorMarkers.SEGMENTS; n++) {
				parts.addAll(door.segmentCells(n));
			}
			parts.addAll(door.coolantCells().subList(0, Math.min(door.coolant, door.coolantCells().size())));
			parts.addAll(door.cableCells().subList(0, Math.min(door.cable, door.cableCells().size())));
			if (!door.fromNothing) {
				door.markers().tank().forEach(cell -> parts.add(door.at(cell)));
			}
			if (door.powered || !door.fromNothing) {
				parts.addAll(door.bedCells());
			}
			if (door.powered) {
				parts.addAll(Fitting.generatorCells(door));
				parts.add(door.powerPoint());
			}
			parts.forEach(pos -> cells.put(pos.asLong(), door.id));
		}
	}

	static boolean isPart(ServerLevel level, BlockPos pos) {
		Map<Long, String> cells = PARTS.get(level.dimension().identifier().toString());
		return cells != null && cells.containsKey(pos.asLong());
	}

	// parts used by hand

	private static InteractionResult use(ServerPlayer player) {
		ItemStack held = player.getMainHandItem();
		String id = CustomItems.idOf(held);
		Parts.Step step = id == null ? null : Parts.stepFor(id);
		if (step == null || !(player.level() instanceof ServerLevel level)) {
			return InteractionResult.PASS;
		}
		for (PartHook hook : HOOKS) {
			if (hook.used(player, id)) {
				return InteractionResult.SUCCESS;
			}
		}
		Door door = STORE.get().doors.stream().filter(each -> each.dimension.equals(level.dimension().identifier().toString()) && each.markers() != null)
			.filter(each -> each.film().distanceTo(player.position()) < SHOW_RANGE / 2).min(Comparator.comparingDouble(each -> each.film().distanceTo(player.position())))
			.orElse(null);
		if (door == null) {
			return InteractionResult.PASS;
		}
		Parts.Progress progress = progress(level, door);
		if (!Parts.open(progress).contains(step)) {
			Parts.Step first = Parts.waitsOn(step, progress);
			Txt.actionBar(player, first != null ? "&cThe ring has to be whole first." : "&7This doorway has all it needs of that.");
			return InteractionResult.SUCCESS;
		}
		BlockPos target = Fitting.target(door, step, player.position());
		if (target == null || !target.closerToCenterThan(player.position(), REACH)) {
			Txt.actionBar(player, "&7Get closer to where it goes or use it on the desk. The outline shows you.");
			return InteractionResult.SUCCESS;
		}
		fit(player, level, door, step, held);
		return InteractionResult.SUCCESS;
	}

	/** Puts the part somebody holds in from the desk, wherever in the ring it goes. Bedrock draws no outline to walk to. False when it takes nothing of that. */
	static boolean fitFromDesk(ServerPlayer player, Door door) {
		String id = CustomItems.idOf(player.getMainHandItem());
		Parts.Step step = id == null ? null : Parts.stepFor(id);
		return step != null && fitFromBag(player, door, step);
	}

	/** The same for one of the parts somebody carries, picked on the desk's screen. */
	static boolean fitFromBag(ServerPlayer player, Door door, Parts.Step step) {
		ItemStack part = carried(player, step);
		if (part.isEmpty() || !(player.level() instanceof ServerLevel level) || !Parts.open(progress(level, door)).contains(step)) {
			return false;
		}
		fit(player, level, door, step, part);
		return true;
	}

	/** A stack of this step's part that somebody has with them, or an empty one. */
	static ItemStack carried(ServerPlayer player, Parts.Step step) {
		return player.getInventory().getNonEquipmentItems().stream().filter(stack -> !stack.isEmpty() && step.part.equals(CustomItems.idOf(stack))).findFirst().orElse(ItemStack.EMPTY);
	}

	private static void fit(ServerPlayer player, ServerLevel level, Door door, Parts.Step step, ItemStack part) {
		Fitting.fit(level, door, step, player.position());
		if (!player.isCreative()) {
			part.shrink(1);
		}
		changed(door);
		if (Parts.ready(progress(level, door))) {
			Txt.send(player, "&bEverything is in. Start it up from the desk.");
		}
	}

	// the desk's orders

	/** Runs the start-up and marks it started at the end of it. */
	static void start(ServerPlayer player, Door door) {
		ServerLevel level = level(door);
		if (level == null || !Parts.ready(progress(level, door)) || !STARTING.add(door.id)) {
			return;
		}
		DoorLook.startUp(level, door, () -> {
			STARTING.remove(door.id);
			door.started = true;
			changed(door);
			for (ServerPlayer near : level.players()) {
				if (near.position().distanceTo(door.film()) < 48) {
					Txt.send(near, "&bThe doorway is running. Dial a copy at the desk.");
				}
			}
		});
	}

	static boolean starting(Door door) {
		return STARTING.contains(door.id);
	}

	/** The copies this desk lists for somebody: a fixed list, or every copy with a node and any other open to them. */
	static List<Copy> listed(ServerPlayer player, Door door) {
		return DeskList.listed(Copies.all(), door.only, copy -> copy.label, Copy::uncounted, copy -> CopyAccess.open(player, copy));
	}

	/** Sets the doorway for a copy, paying first when it is ready but not yet open. Null when it worked, otherwise why not. */
	static @Nullable String dial(ServerPlayer player, Door door, Copy copy) {
		ServerLevel level = level(door);
		if (level == null || !running(level, door)) {
			return "The doorway is not running.";
		}
		if (door.only != null) {
			if (!door.only.contains(copy.label)) {
				return "This desk cannot dial that.";
			}
		} else if (CopyAccess.state(player, copy) == CopyAccess.State.READY) {
			String why = CopyAccess.dial(player, copy);
			if (why != null) {
				return why;
			}
			Txt.send(player, "&a" + copy.title() + " is open to you.");
		} else if (!CopyAccess.open(player, copy)) {
			return "Not everything it needs is done.";
		}
		open(level, door, copy);
		changed(door);
		return null;
	}

	/** The film turns to the copy, and whoever wants through finds a step up to it. */
	private static void open(ServerLevel level, Door door, Copy copy) {
		door.dialled = copy.label;
		Fitting.steps(level, door);
		DoorLook.change(level, door, copy);
	}

	static void hangUp(Door door) {
		door.dialled = null;
		changed(door);
	}

	// the tick

	private static void tick() {
		for (Door door : STORE.get().doors) {
			ServerLevel level = level(door);
			if (level == null || door.markers() == null) {
				continue;
			}
			Vec3 film = door.film();
			boolean near = level.isLoaded(BlockPos.containing(film)) && level.players().stream().anyMatch(player -> player.position().distanceTo(film) < SHOW_RANGE);
			Scene scene = SCENES.get(door.id);
			if (scene != null && (!near || scene.isEnded())) {
				scene.stop();
				SCENES.remove(door.id);
				scene = null;
			}
			if (near && scene == null) {
				SCENES.put(door.id, DoorLook.build(level, door, progress(level, door)));
			}
			if (near && door.dialled != null) {
				walkers(level, door);
			}
		}
	}

	private static void redraw(Door door) {
		Scene scene = SCENES.remove(door.id);
		if (scene != null) {
			scene.stop();
		}
	}

	/**
	 * Sends whoever steps into the film to the dialled copy. Only somebody seen beside the ring a moment before counts, so a person
	 * who comes home into the ring is not sent straight back: they step out and walk in again.
	 */
	private static void walkers(ServerLevel level, Door door) {
		Copy copy = Copies.byLabel(door.dialled);
		Set<UUID> beside = BESIDE.computeIfAbsent(door.id, key -> new HashSet<>());
		if (copy == null || !running(level, door)) {
			beside.clear();
			return;
		}
		Vec3 film = door.film();
		Set<UUID> now = new HashSet<>();
		for (ServerPlayer player : List.copyOf(level.players())) {
			if (player.isSpectator() || player.position().distanceTo(film) > 6) {
				continue;
			}
			Vec3 body = player.position().add(0, 0.9, 0).subtract(film);
			double through = body.dot(door.axis());
			double off = Math.hypot(body.dot(door.across()), body.y);
			if (Math.abs(through) >= 0.6 || off >= door.opening() + 0.3) {
				now.add(player.getUUID());
			} else if (beside.contains(player.getUUID())) {
				walkThrough(level, door, copy, player);
			}
		}
		beside.clear();
		beside.addAll(now);
	}

	private static void walkThrough(ServerLevel level, Door door, Copy copy, ServerPlayer player) {
		if (!com.civilcraft.core.config.Config.get().labs) {
			return;
		}
		if (door.only != null && door.only.contains(copy.label)) {
			CopyAccess.grant(player, copy);
		}
		Vec3 at = player.position();
		if (Trips.go(player, copy, true)) {
			DoorLook.passage(level, at, copy.colour);
			com.civilcraft.vfx.Sfx.play(level, at, SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(), 0.8f, 1.6f);
		}
	}
}
