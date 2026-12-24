package com.civilcraft.world.capitol;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Perms;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.text.Txt;
import com.civilcraft.world.capitol.pass.CityPass;
import com.civilcraft.world.labs.Door;
import com.civilcraft.world.labs.Doors;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Query;
import com.civilcraft.world.protect.Protection.Verdict;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.stats.Stats;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.storage.LevelData;
import org.jspecify.annotations.Nullable;

/**
 * The neutral hub at world spawn: nobody but admins edits blocks, there is no fighting, explosions spare the
 * blocks and hostile mobs stay away. It follows the world spawn until an admin sets it somewhere else.
 */
public final class Capitol {
	static final class State {
		/** Null until an admin sets it; then the Capitol simply follows the world spawn. */
		@Nullable BlockPos center;
		/** True once the environment-adaptive Capitol building has been built. */
		boolean built;
		/** {@code designed} or {@code classic}. Null on a Capitol built before the designed one existed, which is classic. */
		@Nullable String layout;
		/** Where the designed site was laid: its spawn column and the height of its ground course. */
		int siteX;
		int siteZ;
		int datum;
		/** Which plan of the designed site stands there, see {@link CapitolSite#PLAN}. An older one has other places in it. */
		int plan;
		/** A build that has begun and has not ended: its spawn column and the height of its ground course. */
		int @Nullable [] unfinished;
	}

	static final String DESIGNED = "designed";
	static final String CLASSIC = "classic";

	private static final JsonStore<State> STORE = JsonStore.open("capitol.json", State.class, State::new);

	private Capitol() {
	}

	public static void init() {
		CityPass.init();
		Protection.addRule(Capitol::rule);
		CapitolCommand.init();
		Tasks.mustEnd(CapitolBuild::busy);
		ServerPlayerEvents.JOIN.register(player -> {
			if (player.getStats().getValue(Stats.CUSTOM.get(Stats.PLAY_TIME)) == 0) {
				bringInside(player);
			}
			Tasks.later(1, () -> freeFromWalls(player));
			if (Perms.isAdmin(player)) {
				Tasks.later(200, () -> tellWhatIsMissing(player));
			}
		});
		// The first cities went up in a forest and left its leaves and flowers lying about, hundreds of items that wait in their chunks until somebody comes near.
		ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
			if (entity instanceof ItemEntity item && item.getAge() > 0 && isLitter(item)) {
				Tasks.later(1, item::discard);
			}
		});
		net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(Capitol::goOn);
		net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STOPPED.register(server -> CapitolBuild.forget());
		ServerPlayerEvents.AFTER_RESPAWN.register((old, player, alive) -> bringInside(player));
		com.civilcraft.world.capitol.rail.Monorail.init();
		net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(server ->
			Tasks.every(1200, () -> {
				if (isDesigned()) {
					CapitolBuild.refreshSeason(server.overworld(), STORE.get().siteX, STORE.get().siteZ, STORE.get().datum);
				} else if (STORE.get().built && !DESIGNED.equals(STORE.get().layout)) {
					CapitolBuilder.refreshSeason(server.overworld(), center());
				}
			}));
	}

	/** Leaves, seeds and flowers from a felled forest that lie about in the city. */
	static boolean isLitter(ItemEntity item) {
		ItemStack stack = item.getItem();
		return contains((ServerLevel) item.level(), item.blockPosition()) && (stack.is(Items.LEAF_LITTER) || stack.is(Items.WHEAT_SEEDS) || stack.is(Items.STICK)
			|| stack.is(ItemTags.SAPLINGS) || Block.byItem(stack.getItem()).defaultBlockState().is(BlockTags.FLOWERS));
	}

	public static boolean isBuilt() {
		return STORE.get().built;
	}

	/** A build has begun. Written down at once, so that a server that goes down in the middle of it knows where to go on. */
	static void begun(int x, int z, int datum) {
		STORE.get().unfinished = new int[] {x, z, datum};
		STORE.markDirty();
		STORE.save();
	}

	/** Builds on what the last stop of the server cut off. */
	private static void goOn(MinecraftServer server) {
		int[] left = STORE.get().unfinished;
		if (left != null) {
			CivilCraft.LOGGER.info("The Capitol was half built when the server stopped. The build starts again.");
			CapitolBuild.start(server.overworld(), new BlockPos(left[0], left[2], left[1]), () -> CivilCraft.LOGGER.info("The Capitol is built."));
		}
	}

	/** Whoever runs the server has to ask for the city, because it levels the ground. Nothing else would tell them. */
	private static void tellWhatIsMissing(ServerPlayer player) {
		if (player.hasDisconnected() || CapitolBuild.busy() || isDesigned()) {
			return;
		}
		if (STORE.get().built) {
			Txt.send(player, "&eThe Capitol here is from before update 2.0. &f/cca capitol build &eraises the new city on the same spot in about ten seconds. It levels everything within "
				+ CapitolSite.RADIUS + " blocks of the spawn. What is stored in its stations is kept.");
		} else if (Tasks.server().isDedicatedServer()) {
			Txt.send(player, "&eThis world has no Capitol yet. Stand where the city should be, type &f/cca capitol set &eand then &f/cca capitol build&e. It levels everything within "
				+ CapitolSite.RADIUS + " blocks.");
		}
	}

	/** The old rotunda was built. */
	static void markBuilt() {
		STORE.get().built = true;
		STORE.get().layout = CLASSIC;
		STORE.markDirty();
	}

	/** The designed site was built with its spawn in the column ({@code x}, {@code z}) and its ground course at {@code datum}. */
	static void markBuilt(String layout, int x, int z, int datum) {
		State state = STORE.get();
		state.built = true;
		state.layout = layout;
		state.siteX = x;
		state.siteZ = z;
		state.datum = datum;
		state.plan = CapitolSite.PLAN;
		state.unfinished = null;
		STORE.markDirty();
	}

	/** The spawn column of the city at the height of its ground course, or null where no monorail was built. */
	public static @Nullable BlockPos railOrigin() {
		return isDesigned() ? siteBlock(0, 0, 0) : null;
	}

	/** Whether the city stands as the specs of today draw it. One built from an older plan does not count until it is built again. */
	public static boolean isDesigned() {
		State state = STORE.get();
		return state.built && DESIGNED.equals(state.layout) && state.plan == CapitolSite.PLAN;
	}

	/** The height of the ground course when a designed site of any plan has its spawn in this column, or null. */
	static @Nullable Integer datumOf(int x, int z) {
		State state = STORE.get();
		int[] left = state.unfinished;
		if (left != null && left[0] == x && left[1] == z) {
			return left[2];
		}
		return state.built && DESIGNED.equals(state.layout) && state.siteX == x && state.siteZ == z ? state.datum : null;
	}

	/** The game puts newcomers and those without a bed on the highest block near the spawn, which is the dome. They belong on the floor under it. */
	private static void bringInside(ServerPlayer player) {
		BlockPos at = center();
		if (!isDesigned() || player.level() != Tasks.server().overworld() || player.getY() < at.getY() + 6
			|| Math.hypot(player.getX() - at.getX(), player.getZ() - at.getZ()) > 60) {
			return;
		}
		toRoundel(player);
	}

	/** Whoever logged out where a house of the city stands today would come back inside its wall. */
	private static void freeFromWalls(ServerPlayer player) {
		if (!player.hasDisconnected() && !CapitolBuild.busy() && isDesigned() && walledIn(player)) {
			toRoundel(player);
		}
	}

	static boolean walledIn(ServerPlayer player) {
		return !player.isSpectator() && contains(player.level(), player.blockPosition()) && stuck(player);
	}

	static boolean stuck(Entity entity) {
		return !entity.level().noBlockCollision(entity, entity.getBoundingBox().deflate(0.05));
	}

	/** Puts somebody down somewhere on the roundel everybody starts from. */
	static void toRoundel(ServerPlayer player) {
		BlockPos at = center();
		double turn = player.getRandom().nextDouble() * 2 * Math.PI;
		double out = player.getRandom().nextDouble() * 3;
		player.teleportTo(at.getX() + 0.5 + Math.cos(turn) * out, at.getY(), at.getZ() + 0.5 + Math.sin(turn) * out);
		player.resetFallDistance();
	}

	/** The block position of a spot of the designed site, from its place in the site frame. */
	static BlockPos siteBlock(int x, int y, int z) {
		State state = STORE.get();
		return CapitolBuild.world(state.siteX, state.siteZ, state.datum, x, y, z);
	}

	/** The building of the overworld's Capitol somebody stands in, by its spec without the {@code capitol_}. Null in the streets. */
	public static @Nullable String building(BlockPos pos) {
		if (!isDesigned()) {
			return null;
		}
		BlockPos at = pos.subtract(siteBlock(0, 0, 0));
		return CapitolBuild.layout().buildingAt(at.getX(), at.getY(), at.getZ());
	}

	/** A named place a spec of the designed site gives in its {@code markers}, or null when the site has none by that name. */
	public static @Nullable Marker marker(String name) {
		if (!isDesigned()) {
			return null;
		}
		CapitolSite.Spot spot = CapitolBuild.layout().markers().get(name);
		if (spot == null) {
			return null;
		}
		net.minecraft.core.Direction facing = net.minecraft.core.Direction.byName(spot.facing());
		return new Marker(siteBlock(spot.x(), spot.y(), spot.z()), facing == null ? net.minecraft.core.Direction.SOUTH : facing);
	}

	/** Where a marker stands and which way it faces. */
	public record Marker(BlockPos pos, net.minecraft.core.Direction facing) {
	}

	private static @Nullable BlockPos streetsFrom;
	private static Streets streets = new Streets(java.util.List.of());

	/** The streets of the site, for whoever is shown the way. There are none on a Capitol that is not designed. */
	public static Streets streets() {
		if (!isDesigned()) {
			return new Streets(java.util.List.of());
		}
		BlockPos origin = siteBlock(0, 0, 0);
		if (!origin.equals(streetsFrom)) {
			java.util.List<java.util.List<net.minecraft.world.phys.Vec3>> lines = new java.util.ArrayList<>();
			for (java.util.List<CapitolSite.Pos> line : CapitolBuild.layout().streets()) {
				lines.add(line.stream().map(pos -> net.minecraft.world.phys.Vec3.atBottomCenterOf(siteBlock(pos.x(), pos.y(), pos.z()))).toList());
			}
			streets = new Streets(lines);
			streetsFrom = origin;
		}
		return streets;
	}

	/**
	 * What the doorway hall hands to the doorway: where each of its marks is (ring mount, slots and segments, leaves, desk, coolant
	 * and cable) and the one copy it may ever be dialled to. Null on a Capitol that is not designed.
	 */
	public static @Nullable Doorway doorway() {
		if (!isDesigned()) {
			return null;
		}
		CapitolSite.Doorway site = CapitolBuild.layout().doorway();
		java.util.Map<String, Marker> marks = new java.util.LinkedHashMap<>();
		for (java.util.Map.Entry<String, CapitolSite.Spot> entry : site.marks().entrySet()) {
			CapitolSite.Spot spot = entry.getValue();
			net.minecraft.core.Direction facing = net.minecraft.core.Direction.byName(spot.facing());
			marks.put(entry.getKey(), new Marker(siteBlock(spot.x(), spot.y(), spot.z()), facing == null ? net.minecraft.core.Direction.SOUTH : facing));
		}
		return new Doorway(site.copy(), java.util.Map.copyOf(marks));
	}

	/**
	 * Sets the one real doorway up in the doorway hall, broken as the hall left it and able to dial only the copy the hall names. It is
	 * built from the hall's own marks wherever the hall was laid, and a doorway left by an earlier build is taken away first, since the
	 * build has just laid the ground it stood on again. Does nothing on a Capitol that is not designed.
	 */
	static void placeDoorway(ServerLevel level) {
		Doorway hall = doorway();
		CapitolSite.Placement at = CapitolBuild.layout().hallPlacement();
		if (hall == null || at == null) {
			return;
		}
		State state = STORE.get();
		Doors.discard(level, CapitolSite.DOORWAY_HALL);
		Door door = Doors.place(level, CapitolSite.DOORWAY_HALL, state.siteX + at.dx(), state.datum, state.siteZ + at.dz(), at.turns(), java.util.List.of(hall.copy()));
		if (door == null) {
			CivilCraft.LOGGER.warn("The Capitol's doorway could not be set up: the doorway hall has no marks to build it from");
			return;
		}
		Marker desk = hall.marks().get("desk");
		if (desk != null && !door.desk().equals(desk.pos())) {
			CivilCraft.LOGGER.warn("The Capitol's doorway has its desk at {} but the hall marks it at {}", door.desk(), desk.pos());
		}
	}

	/** The one doorway the Capitol set up in its doorway hall, or null when the Capitol is not designed or has none yet. */
	public static @Nullable Door doorwayDoor() {
		return isDesigned() ? Doors.of(Tasks.server().overworld(), CapitolSite.DOORWAY_HALL) : null;
	}

	/** The doorway hall's marks by name and the copy it may dial. */
	public record Doorway(String copy, java.util.Map<String, Marker> marks) {
	}

	/** Makes the protected radius fit the designed site. It is only ever raised, so a larger value an admin chose stays. */
	static void widen() {
		if (Config.get().capitolRadius < CapitolSite.RADIUS) {
			Config.get().capitolRadius = CapitolSite.RADIUS;
			Config.save();
		}
	}

	public static BlockPos center() {
		BlockPos set = STORE.get().center;
		return set != null ? set : Tasks.server().overworld().getRespawnData().pos();
	}

	public static int radius() {
		return Config.get().capitolRadius;
	}

	/** Only the overworld has a Capitol. Height does not matter: the zone is a cylinder. */
	public static boolean contains(ServerLevel level, BlockPos pos) {
		return level.dimension() == Level.OVERWORLD && within(center(), radius(), pos);
	}

	/** Whether a chunk belongs to the city, where time leaves the blocks alone. */
	public static boolean keeps(ServerLevel level, ChunkPos chunk) {
		return level.dimension() == Level.OVERWORLD && isDesigned() && within(center(), CapitolSite.RADIUS, new BlockPos(chunk.getMiddleBlockX(), 0, chunk.getMiddleBlockZ()));
	}

	static boolean within(BlockPos center, int radius, BlockPos pos) {
		long dx = pos.getX() - center.getX();
		long dz = pos.getZ() - center.getZ();
		return dx * dx + dz * dz <= (long) radius * radius;
	}

	/** Moves the Capitol, and the world spawn with it. */
	static void setCenter(ServerLevel level, BlockPos pos, float yaw) {
		STORE.get().center = pos.immutable();
		STORE.markDirty();
		level.setRespawnData(LevelData.RespawnData.of(level.dimension(), pos, yaw, 0));
	}

	private static Verdict rule(Query query) {
		return switch (query.action()) {
			case BREAK, PLACE, CONTAINER -> contains(query.level(), query.pos()) ? Verdict.deny("&cThe Capitol is protected.") : Verdict.PASS;
			case PVP -> contains(query.level(), query.pos()) || contains(query.level(), query.player().blockPosition())
				? Verdict.deny("&cNo fighting in the Capitol.") : Verdict.PASS;
			case EXPLOSION, SPAWN -> contains(query.level(), query.pos()) ? Verdict.DENY : Verdict.PASS;
			// Machinery built inside keeps working; only a piston reaching in from outside is refused.
			case MACHINE -> contains(query.level(), query.pos()) && !contains(query.level(), query.origin())
				? Verdict.DENY : Verdict.PASS;
		};
	}
}
