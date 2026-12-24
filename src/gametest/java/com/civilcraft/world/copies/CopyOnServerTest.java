package com.civilcraft.world.copies;

import com.civilcraft.core.Tester;
import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Trigger;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.stats.Mana;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.world.structure.StructureSpec;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.lang.reflect.Field;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import java.util.stream.Collectors;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * A copy on a running server and without a client: its world opens, every kind of place in it stands whole and can be walked into from the land
 * round it, its creatures live, its gear does what it says it has and its keeper can be fought to the end and leaves the floor as it was.
 * Runs only for the label in {@code CC_COPY}, since it makes a lot of ground.
 */
public class CopyOnServerTest {
	private static final String TAG = "[onserver] ", OWNER = "onserver";

	private record Step(String what, int then, Runnable act) {
	}

	private final Deque<Step> steps = new ArrayDeque<>();
	private final List<String> bugs = new ArrayList<>();
	private final Set<Long> forced = new HashSet<>();
	private int pause;
	private Copy copy;
	private ServerLevel level;
	private CopySites sites;
	private ServerPlayer player;

	private static void log(String line) {
		System.out.println(TAG + line);
	}

	private void bug(String line) {
		bugs.add(line);
		log("BUG " + line);
	}

	private void next(String what, int then, Runnable act) {
		steps.add(new Step(what, then, act));
	}

	@GameTest(maxTicks = 40000)
	public void aCopyStandsAndItsKeeperCanBeFought(GameTestHelper helper) {
		String label = System.getenv("CC_COPY");
		if (label == null || label.isBlank()) {
			helper.succeed();
			return;
		}
		copy = Copies.byLabel(label);
		MinecraftServer server = helper.getLevel().getServer();
		next("opening", 1, () -> {
			level = CopyWorlds.level(copy);
			sites = CopyWorlds.sites(copy);
			BlockPos in = sites.arrival();
			log("arrival " + in.toShortString() + ", subject " + sites.subject() + ", thin point " + sites.thinPoint() + ", post " + sites.post());
			for (CopySites.Placed place : sites.bossPlaces()) {
				log("keeper's place " + place.zone("boss").toShortString() + " turned " + place.rotation());
			}
			for (CopySites.Placed place : sites.near(in.getX(), in.getZ(), 700)) {
				log("near: " + place.name() + " at " + place.middleX() + " " + place.y() + " " + place.middleZ() + " turned " + place.rotation());
			}
			load(in, 48);
			player = join(server, level, top(in.getX(), in.getZ()));
		});
		next("spots", 1, () -> {
			spot("arrival", top(sites.arrival().getX(), sites.arrival().getZ()));
			spot("subject", sites.subject());
			spot("thin point", sites.thinPoint());
			spot("post", sites.post());
		});
		next("places", 1, () -> {
			Set<String> ids = new LinkedHashSet<>();
			copy.sites().forEach(site -> ids.add(site.spec()));
			for (String id : ids) {
				CopySites.Placed placed = sites.nearest(sites.arrival().getX(), sites.arrival().getZ(), each -> each.spec().id().equals(id));
				if (placed == null) {
					bug("no " + id + " within reach of the way in");
				} else {
					guards(placed);
					steps.addFirst(new Step(id, 1, () -> place(placed)));
				}
			}
			for (Copy.Stand stand : copy.stands()) {
				steps.addFirst(new Step(stand.spec(), 1, () -> place(sites.standing(stand.spec()))));
			}
			for (CopySites.Placed placed : sites.bossPlaces()) {
				steps.addFirst(new Step(placed.spec().id(), 1, () -> place(placed)));
			}
		});
		next("heights", 1, this::heights);
		next("counts", 1, this::counts);
		next("what would fall off", 1, this::loose);
		next("boxes", 1, this::boxes);
		next("creatures", 100, this::creatures);
		next("after the creatures", 5, this::afterCreatures);
		next("gear", 1, this::gear);
		next("keeper", 40, this::wake);

		helper.onEachTick(() -> {
			if (pause-- > 0) {
				return;
			}
			while (!steps.isEmpty()) {
				Step step = steps.poll();
				try {
					step.act.run();
				} catch (RuntimeException | Error thrown) {
					StackTraceElement ours = java.util.Arrays.stream(thrown.getStackTrace()).filter(each -> each.getClassName().startsWith("com.civilcraft")).findFirst().orElse(null);
					bug(step.what + " threw " + thrown + " at " + ours);
					thrown.printStackTrace();
				}
				if (step.then > 0) {
					pause = step.then;
					return;
				}
			}
			if (player != null) {
				server.getPlayerList().remove(player);
				player = null;
				for (long chunk : forced) {
					level.setChunkForced(ChunkPos.unpack(chunk).x(), ChunkPos.unpack(chunk).z(), false);
				}
				log(bugs.isEmpty() ? "nothing is wrong with " + copy.label : bugs.size() + " things are wrong with " + copy.label);
				bugs.forEach(line -> log("  " + line));
			}
			helper.assertTrue(bugs.isEmpty(), bugs.size() + " things are wrong with " + copy.label + ", the first: " + (bugs.isEmpty() ? "" : bugs.getFirst()));
			helper.succeed();
		});
	}

	private static ServerPlayer join(MinecraftServer server, ServerLevel level, BlockPos at) {
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "copy-visitor"), false);
		ServerPlayer player = new ServerPlayer(server, server.overworld(), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, player, cookie);
		player.teleportTo(level, at.getX() + 0.5, at.getY(), at.getZ() + 0.5, Set.of(), 0, 0, true);
		player.setGameMode(GameType.SURVIVAL);
		Tester.set(player.getUUID(), true);
		return player;
	}

	/** Makes the ground here and keeps it going, since the test server waits for nobody. */
	private void load(BlockPos at, int reach) {
		for (int cx = at.getX() - reach >> 4; cx <= at.getX() + reach >> 4; cx++) {
			for (int cz = at.getZ() - reach >> 4; cz <= at.getZ() + reach >> 4; cz++) {
				level.getChunk(cx, cz);
				if (forced.add(ChunkPos.pack(cx, cz))) {
					level.setChunkForced(cx, cz, true);
				}
			}
		}
	}

	private BlockPos top(int x, int z) {
		return new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
	}

	private static String name(BlockState state) {
		return BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
	}

	private void spot(String what, BlockPos at) {
		if (at == null) {
			bug("no " + what);
			return;
		}
		load(at, 24);
		BlockState under = level.getBlockState(at.below()), feet = level.getBlockState(at), head = level.getBlockState(at.above());
		log(what + " at " + at.toShortString() + ": on " + name(under) + ", in " + name(feet) + " and " + name(head));
		if (!free(feet) || !free(head)) {
			bug(what + " is inside " + name(feet) + " and " + name(head));
		}
		if (!floor(under)) {
			bug(what + " has nothing under it but " + name(under));
		}
	}

	// the places

	private static boolean free(BlockState s) {
		if (s.getBlock() instanceof DoorBlock || s.getBlock() instanceof FenceGateBlock || s.getBlock() instanceof TrapDoorBlock || climbs(s)) {
			return true;
		}
		var shape = s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
		return shape.isEmpty() || shape.max(Direction.Axis.Y) < 0.2;
	}

	private static boolean floor(BlockState s) {
		var shape = s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
		double top = shape.isEmpty() ? 0 : shape.max(Direction.Axis.Y);
		return top >= 0.4 && top <= 1.0;
	}

	private static boolean climbs(BlockState s) {
		return s.is(BlockTags.CLIMBABLE) || !s.getFluidState().isEmpty();
	}

	/** A box of the world as somebody on foot sees it: 1 free, 2 a floor, 4 something to climb. */
	private final class Walk {
		final int x0, y0, z0, sx, sy, sz;
		final byte[] kinds;
		final boolean[] seen;
		final Map<BlockState, Byte> known = new HashMap<>();

		Walk(int x0, int y0, int z0, int x1, int y1, int z1) {
			this.x0 = x0;
			this.y0 = y0;
			this.z0 = z0;
			sx = x1 - x0 + 1;
			sy = y1 - y0 + 1;
			sz = z1 - z0 + 1;
			kinds = new byte[sx * sy * sz];
			seen = new boolean[kinds.length];
			BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
			for (int x = x0; x <= x1; x++) {
				for (int z = z0; z <= z1; z++) {
					for (int y = y0; y <= y1; y++) {
						kinds[index(x, y, z)] = known.computeIfAbsent(level.getBlockState(at.set(x, y, z)), s -> (byte) ((free(s) ? 1 : 0) | (floor(s) ? 2 : 0) | (climbs(s) ? 4 : 0)));
					}
				}
			}
		}

		int index(int x, int y, int z) {
			return ((x - x0) * sz + z - z0) * sy + y - y0;
		}

		boolean in(int x, int y, int z) {
			return x >= x0 && y > y0 && z >= z0 && x < x0 + sx && y < y0 + sy - 1 && z < z0 + sz;
		}

		boolean is(int x, int y, int z, int what) {
			return (kinds[index(x, y, z)] & what) != 0;
		}

		boolean stand(int x, int y, int z) {
			return is(x, y, z, 1) && is(x, y + 1, z, 1) && (is(x, y - 1, z, 2) || is(x, y, z, 4) || is(x, y - 1, z, 4));
		}

		void from(List<BlockPos> starts) {
			ArrayDeque<int[]> queue = new ArrayDeque<>();
			for (BlockPos at : starts) {
				if (in(at.getX(), at.getY(), at.getZ()) && stand(at.getX(), at.getY(), at.getZ()) && !seen[index(at.getX(), at.getY(), at.getZ())]) {
					seen[index(at.getX(), at.getY(), at.getZ())] = true;
					queue.add(new int[] {at.getX(), at.getY(), at.getZ()});
				}
			}
			while (!queue.isEmpty()) {
				int[] at = queue.poll();
				if (is(at[0], at[1], at[2], 4) || is(at[0], at[1] - 1, at[2], 4)) {
					go(queue, at[0], at[1] + 1, at[2]);
					go(queue, at[0], at[1] - 1, at[2]);
				}
				for (Direction way : Direction.Plane.HORIZONTAL) {
					int x = at[0] + way.getStepX(), z = at[2] + way.getStepZ();
					for (int dy : new int[] {0, 1, -1, -2, -3}) {
						int y = at[1] + dy;
						if (!in(x, y, z) || !stand(x, y, z) || dy == 1 && !(at[1] + 2 < y0 + sy && is(at[0], at[1] + 2, at[2], 1)) || dy < 0 && !(is(x, at[1], z, 1) && is(x, at[1] + 1, z, 1))) {
							continue;
						}
						go(queue, x, y, z);
						break;
					}
				}
			}
		}

		private void go(ArrayDeque<int[]> queue, int x, int y, int z) {
			if (in(x, y, z) && stand(x, y, z) && !seen[index(x, y, z)]) {
				seen[index(x, y, z)] = true;
				queue.add(new int[] {x, y, z});
			}
		}

		boolean near(BlockPos at, int reach) {
			for (int dx = -reach; dx <= reach; dx++) {
				for (int dz = -reach; dz <= reach; dz++) {
					for (int dy = -2; dy <= 1; dy++) {
						if (in(at.getX() + dx, at.getY() + dy, at.getZ() + dz) && seen[index(at.getX() + dx, at.getY() + dy, at.getZ() + dz)]) {
							return true;
						}
					}
				}
			}
			return false;
		}
	}

	/** Whether a place stands as it was drawn and somebody who comes over the land gets to everything in it. */
	private void place(CopySites.Placed placed) {
		StructureSpec spec = placed.spec();
		String who = spec.id() + " at " + placed.middleX() + " " + placed.middleZ() + " turned " + placed.rotation();
		load(new BlockPos(placed.middleX(), 0, placed.middleZ()), Math.max(placed.width(), placed.depth()) / 2 + 14);
		int blocks = 0, wrong = 0, filled = 0;
		Map<String, Integer> kinds = new HashMap<>();
		for (int sx = 0; sx < spec.sizeX(); sx++) {
			for (int sz = 0; sz < spec.sizeZ(); sz++) {
				int lowest = spec.lowest(sx, sz);
				for (int sy = lowest; lowest >= 0 && sy < spec.sizeY(); sy++) {
					BlockState want = spec.state(sx, sy, sz), is = level.getBlockState(placed.at(sx, sy, sz));
					if (want.isAir()) {
						if (!is.isAir()) {
							filled++;
							kinds.merge("nothing became " + name(is), 1, Integer::sum);
						}
						continue;
					}
					blocks++;
					if (is.getBlock() != want.getBlock()) {
						wrong++;
						kinds.merge(name(want) + " became " + name(is), 1, Integer::sum);
					}
				}
			}
		}
		String most = kinds.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(5).map(each -> each.getKey() + " x" + each.getValue()).collect(Collectors.joining(", "));
		log(who + ": " + blocks + " blocks, " + wrong + " are something else, " + filled + " should be open and are not. " + most);
		if (wrong > blocks / 200 || filled > 40) {
			bug(who + " does not stand as it was drawn: " + most);
		}
		int out = 8, x0 = placed.x() - out - 2, z0 = placed.z() - out - 2, x1 = placed.x() + placed.width() + out + 2, z1 = placed.z() + placed.depth() + out + 2;
		Walk walk = new Walk(x0, placed.y() - 6, z0, x1, placed.y() + spec.sizeY() + 14, z1);
		List<BlockPos> starts = new ArrayList<>();
		for (int x = placed.x() - out; x <= placed.x() + placed.width() + out; x++) {
			starts.add(top(x, placed.z() - out));
			starts.add(top(x, placed.z() + placed.depth() + out));
		}
		for (int z = placed.z() - out; z <= placed.z() + placed.depth() + out; z++) {
			starts.add(top(placed.x() - out, z));
			starts.add(top(placed.x() + placed.width() + out, z));
		}
		walk.from(starts);
		for (StructureSpec.NoteMarker note : spec.notes()) {
			BlockPos at = placed.at(note.x(), note.y(), note.z());
			if (!(level.getBlockEntity(at) instanceof LecternBlockEntity stand) || !stand.hasBook()) {
				bug(who + ": there is no book \"" + note.title() + "\" at " + at.toShortString());
			}
			if (!walk.near(at, 2)) {
				bug(who + ": nobody gets to the note \"" + note.title() + "\" at " + at.toShortString() + " (" + note.x() + " " + note.y() + " " + note.z() + " in the drawing)");
			}
		}
		for (StructureSpec.LootMarker box : spec.loot()) {
			BlockPos at = placed.at(box.x(), box.y(), box.z());
			if (!(level.getBlockEntity(at) instanceof Container)) {
				bug(who + ": there is no box at " + at.toShortString() + " but " + name(level.getBlockState(at)));
			} else if (!walk.near(at, 2)) {
				bug(who + ": nobody gets to the box at " + at.toShortString() + " (" + box.x() + " " + box.y() + " " + box.z() + " in the drawing)");
			}
		}
		if (spec.id().equals(copy.bossPlace())) {
			for (String zone : new String[] {"boss", "tunnel"}) {
				if (!walk.near(placed.zone(zone), 1)) {
					bug(who + ": nobody gets to the " + zone + " at " + placed.zone(zone).toShortString());
				}
			}
		}
	}

	/** Compares the height map with the ground, since creatures and people are put down by the height map. */
	private void heights() {
		Map<String, Integer> low = new TreeMap<>();
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		int columns = 0, ours = 0;
		for (long chunk : forced) {
			ChunkPos pos = ChunkPos.unpack(chunk);
			for (int x = pos.getMinBlockX(); x <= pos.getMaxBlockX(); x++) {
				for (int z = pos.getMinBlockZ(); z <= pos.getMaxBlockZ(); z++) {
					columns++;
					int says = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
					for (int y = level.getMaxY(); y >= says; y--) {
						BlockState state = level.getBlockState(at.set(x, y, z));
						if (!state.isAir() && !state.is(BlockTags.LEAVES) && !free(state)) {
							low.merge(name(state), 1, Integer::sum);
							ours += BuiltInRegistries.BLOCK.getKey(state.getBlock()).getNamespace().equals("minecraft") ? 0 : 1;
							break;
						}
					}
				}
			}
		}
		log(columns + " columns, the height map looks through " + low);
		if (ours > 0) {
			bug("the height map does not see the copy's own ground in " + ours + " of " + columns + " columns");
		}
	}

	/** What the loaded ground is made of and what stands on it, rarest last. */
	private void counts() {
		Map<String, Integer> all = new HashMap<>();
		for (long chunk : forced) {
			for (var section : level.getChunk(ChunkPos.unpack(chunk).x(), ChunkPos.unpack(chunk).z()).getSections()) {
				section.getStates().count((state, many) -> {
					if (!state.isAir()) {
						all.merge(name(state), many, Integer::sum);
					}
				});
			}
		}
		log("in " + forced.size() + " chunks: " + all.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).map(each -> each.getKey() + " " + each.getValue()).collect(Collectors.joining(", ")));
		for (Copy.Ore ore : copy.ores()) {
			if (all.getOrDefault(ore.blockId(), 0) == 0) {
				bug("there is no " + ore.blockId() + " in " + forced.size() + " chunks");
			}
		}
	}

	/**
	 * What the next change beside it would knock down: plants, lanterns, carpets and signs that stand on or hang from the wrong thing. Water with
	 * nothing beside it is only counted, since a copy may have a fall in it on purpose.
	 */
	private void loose() {
		Map<String, Integer> kinds = new HashMap<>();
		Map<String, BlockPos> where = new HashMap<>();
		Map<BlockState, Boolean> sure = new HashMap<>();
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		int running = 0;
		List<BlockPos> runs = new ArrayList<>();
		for (long chunk : forced) {
			var here = level.getChunk(ChunkPos.unpack(chunk).x(), ChunkPos.unpack(chunk).z());
			var sections = here.getSections();
			for (int i = 0; i < sections.length; i++) {
				var section = sections[i];
				if (section.hasOnlyAir() || !section.getStates().maybeHas(state -> !sure.computeIfAbsent(state, each -> each.isAir() || each.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE, BlockPos.ZERO)))) {
					continue;
				}
				int y0 = here.getSectionYFromSectionIndex(i) << 4;
				for (int cell = 0; cell < 4096; cell++) {
					BlockState state = section.getBlockState(cell & 15, cell >> 8, cell >> 4 & 15);
					if (sure.computeIfAbsent(state, each -> each.isAir() || each.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE, BlockPos.ZERO))) {
						continue;
					}
					at.set(here.getPos().getMinBlockX() + (cell & 15), y0 + (cell >> 8), here.getPos().getMinBlockZ() + (cell >> 4 & 15));
					if (!state.canSurvive(level, at)) {
						String kind = name(state) + " over " + name(level.getBlockState(at.below()));
						kinds.merge(kind, 1, Integer::sum);
						where.putIfAbsent(kind, at.immutable());
					}
					if (state.getBlock() instanceof LiquidBlock && state.getFluidState().isSource() && open(at)) {
						running++;
						if (runs.size() < 6 && runs.stream().noneMatch(each -> each.closerThan(at, 40))) {
							runs.add(at.immutable());
						}
					}
				}
			}
		}
		log(running + " blocks of water would run off at the next change beside them" + (runs.isEmpty() ? "" : ", as at " + runs.stream().map(BlockPos::toShortString).collect(Collectors.joining(" and "))));
		if (!kinds.isEmpty()) {
			bug("would fall off: " + kinds.entrySet().stream().sorted((x, y) -> y.getValue() - x.getValue()).map(each -> each.getKey() + " x" + each.getValue() + " as at " + where.get(each.getKey()).toShortString()).collect(Collectors.joining(", ")));
		}
	}

	private boolean open(BlockPos at) {
		for (Direction way : Direction.values()) {
			BlockPos beside = at.relative(way);
			if (way != Direction.UP && forced.contains(ChunkPos.pack(beside.getX() >> 4, beside.getZ() >> 4)) && level.getBlockState(beside).isAir()) {
				return true;
			}
		}
		return false;
	}

	/** Somebody walks up to a place, and whoever keeps it comes out. */
	private void guards(CopySites.Placed placed) {
		if (placed.guards().isEmpty()) {
			return;
		}
		AABB round = new AABB(placed.x(), level.getMinY(), placed.z(), placed.x() + placed.width(), level.getMaxY(), placed.z() + placed.depth()).inflate(12, 0, 12);
		steps.addFirst(new Step("who keeps " + placed.name(), 1, () -> {
			List<Mob> out = level.getEntitiesOfClass(Mob.class, round, mob -> mob.isPersistenceRequired() && mob.entityTags().contains(Packs.TAG));
			for (Mob mob : out) {
				BlockPos feet = mob.blockPosition();
				boolean stuck = !free(level.getBlockState(feet)) && !floor(level.getBlockState(feet));
				String line = placed.name() + ": " + mob.getName().getString() + " at " + feet.toShortString() + ", " + (feet.getY() - placed.y()) + " over its floor, in " + name(level.getBlockState(feet)) + " on " + name(level.getBlockState(feet.below()));
				if (stuck || feet.getY() < placed.y() - 30) {
					bug(line);
				} else {
					log(line);
				}
				mob.discard();
			}
			if (out.size() < placed.guards().size()) {
				bug(placed.name() + ": " + out.size() + " of " + placed.guards().size() + " came out");
			}
		}));
		steps.addFirst(new Step("walking up to " + placed.name(), 80, () -> {
			BlockPos near = top(placed.x() - 10, placed.middleZ());
			player.teleportTo(level, near.getX() + 0.5, near.getY(), near.getZ() + 0.5, Set.of(), 0, 0, true);
			Damage.heal(player, 1e9);
		}));
	}

	/** Writes boxes of the world, counted from where people step out, when {@code CC_BOXES} names a folder with a boxes.txt in it: a name and x x y y z z on each line. */
	private void boxes() {
		String folder = System.getenv("CC_BOXES");
		if (folder == null || folder.isBlank()) {
			return;
		}
		BlockPos in = sites.arrival();
		try {
			for (String line : Files.readAllLines(Path.of(folder, "boxes.txt"))) {
				String[] p = line.trim().split("\\s+");
				if (p.length < 7) {
					continue;
				}
				int[] n = new int[6];
				for (int i = 0; i < 6; i++) {
					n[i] = Integer.parseInt(p[i + 1]);
				}
				Map<BlockState, Integer> ids = new LinkedHashMap<>();
				int sx = n[1] - n[0] + 1, sy = n[3] - n[2] + 1, sz = n[5] - n[4] + 1, i = 0;
				int[] all = new int[sx * sy * sz];
				for (int x = n[0]; x <= n[1]; x++) {
					for (int z = n[4]; z <= n[5]; z++) {
						for (int y = n[2]; y <= n[3]; y++) {
							all[i++] = ids.computeIfAbsent(level.getBlockState(new BlockPos(in.getX() + x, y, in.getZ() + z)), s -> ids.size());
						}
					}
				}
				try (var out = new java.io.DataOutputStream(new java.io.BufferedOutputStream(new java.util.zip.GZIPOutputStream(Files.newOutputStream(Path.of(folder, p[0] + ".vox")))))) {
					out.write(("{\"from\":[" + n[0] + "," + n[2] + "," + n[4] + "],\"size\":[" + sx + "," + sy + "," + sz + "],\"states\":" + ids.size() + "}\n").getBytes());
					for (BlockState state : ids.keySet()) {
						String text = state.toString();
						out.write((text.substring(6, text.indexOf('}')) + text.substring(text.indexOf('}') + 1) + "\n").getBytes());
					}
					for (int each : all) {
						out.writeShort(each);
					}
				}
				log("wrote " + p[0]);
			}
		} catch (java.io.IOException error) {
			throw new java.io.UncheckedIOException(error);
		}
	}

	// creatures and gear

	private final List<UUID> spawned = new ArrayList<>();

	private void home() {
		BlockPos in = sites.arrival();
		player.teleportTo(level, in.getX() + 0.5, top(in.getX(), in.getZ()).getY(), in.getZ() + 0.5, Set.of(), 0, 0, true);
		Damage.heal(player, 1e9);
		Mana.restore(player, 1e9);
	}

	private void creatures() {
		home();
		List<MobType> types = new ArrayList<>();
		copy.locals().forEach(local -> types.add(local.type()));
		if (copy.hunter() != null) {
			types.add(copy.hunter());
		}
		int at = 0;
		for (MobType type : types) {
			double angle = Math.PI * 2 * at++ / types.size();
			BlockPos stand = top((int) (player.getX() + Math.cos(angle) * 6), (int) (player.getZ() + Math.sin(angle) * 6));
			Mob mob = Packs.spawn(copy, type, level, Vec3.atBottomCenterOf(stand), 2, 1.0);
			mob.setPersistenceRequired();
			mob.setTarget(player);
			spawned.add(mob.getUUID());
			log("made " + type.id() + " with " + Math.round(mob.getMaxHealth()) + " health at " + stand.toShortString() + ", on " + name(level.getBlockState(stand.below())) + ", in " + name(level.getBlockState(stand))
				+ ", loaded " + level.hasChunk(stand.getX() >> 4, stand.getZ() >> 4) + ", " + mob.position());
		}
	}

	private void afterCreatures() {
		for (UUID id : spawned) {
			Entity mob = level.getEntity(id);
			if (mob == null || !mob.isAlive()) {
				bug("a creature of the copy was gone within five seconds");
			} else {
				log(mob.getName().getString() + " is alive " + Math.round(mob.distanceTo(player)) + " blocks off");
				mob.discard();
			}
		}
	}

	private Mob dummy(double ahead) {
		Vec3 look = player.getLookAngle().multiply(1, 0, 1).normalize();
		Mob mob = Mobs.spawnTiered(EntityTypes.ZOMBIE, level, player.position().add(look.scale(ahead)), 10, 1, OWNER);
		mob.setNoAi(true);
		Mobs.setMaxHp(mob, 1e8);
		mob.setHealth(mob.getMaxHealth());
		mob.setPersistenceRequired();
		return mob;
	}

	private InteractionResult click(boolean sneaking) {
		player.setShiftKeyDown(sneaking);
		InteractionResult result = player.gameMode.useItem(player, level, player.getMainHandItem(), InteractionHand.MAIN_HAND);
		player.setShiftKeyDown(false);
		player.releaseUsingItem();
		return result;
	}

	private void gear() {
		List<CustomItem> items = new ArrayList<>();
		for (Kit.Entry entry : Kit.entries()) {
			if (entry.copy() == copy && !entry.ore()) {
				CustomItem item = CustomItems.find(entry.id());
				if (item == null) {
					bug("there is no item " + entry.id());
				} else if (!item.kind().isArmor()) {
					items.add(item);
				}
			}
		}
		log(items.size() + " things to use");
		Deque<Step> more = new ArrayDeque<>();
		more.add(new Step("armour", 40, () -> {
			home();
			for (Kit.Entry entry : Kit.entries()) {
				CustomItem item = entry.copy() == copy ? CustomItems.find(entry.id()) : null;
				if (item != null && item.kind().isArmor()) {
					player.setItemSlot(item.kind().slot(), CustomItems.resolve(item.id(), 1));
				}
			}
		}));
		more.add(new Step("armour hit", 40, () -> {
			Mob mob = dummy(2);
			Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1));
			Abilities.fire(player, Trigger.ON_DAMAGED, AbilityContext.entity(mob, 50));
			Abilities.fire(player, Trigger.ON_HIT, AbilityContext.entity(mob, 50));
			Abilities.fire(player, Trigger.PASSIVE, AbilityContext.NONE);
			log("in the whole set " + Math.round(Vitals.maxHp(player)) + " health");
		}));
		more.add(new Step("armour off", 5, () -> {
			for (EquipmentSlot slot : new EquipmentSlot[] {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
				player.setItemSlot(slot, ItemStack.EMPTY);
			}
			Mobs.endOwner(OWNER);
		}));
		for (CustomItem item : items) {
			String id = item.id();
			more.add(new Step(id + " in the hand", 24, () -> {
				home();
				Mobs.endOwner(OWNER);
				player.setItemSlot(EquipmentSlot.MAINHAND, CustomItems.resolve(id, 1));
			}));
			more.add(new Step(id + " hits", 12, () -> {
				Mob mob = dummy(2.5);
				double before = Vitals.hp(mob);
				AttackEntityCallback.EVENT.invoker().interact(player, level, InteractionHand.MAIN_HAND, mob, null);
				Damage.deal(mob, player, Hit.melee(Damage.meleeBase(player)).ignoringIFrames());
				Abilities.fire(player, Trigger.ON_HIT, AbilityContext.entity(mob, 50));
				if (item.kind().isWeapon()) {
					log(id + " took " + Math.round(before - Vitals.hp(mob)) + " from a mob with " + Math.round(before) + ", a blow is " + Math.round(Damage.meleeBase(player)));
					if (Vitals.hp(mob) >= before) {
						bug(id + " does no damage");
					}
				}
			}));
			for (Trigger trigger : new Trigger[] {Trigger.RIGHT_CLICK, Trigger.SNEAK_RIGHT_CLICK, Trigger.LEFT_CLICK}) {
				if (item.abilities().stream().noneMatch(each -> each.trigger() == trigger)) {
					continue;
				}
				more.add(new Step(id + " " + trigger.label(), 60, () -> {
					Mana.restore(player, 1e9);
					boolean did = trigger == Trigger.LEFT_CLICK ? Abilities.fire(player, trigger, AbilityContext.NONE) : click(trigger == Trigger.SNEAK_RIGHT_CLICK).consumesAction();
					log(id + " " + trigger.label() + ": " + did);
					if (!did) {
						bug(id + " does nothing on " + trigger.label());
					}
				}));
			}
			more.add(new Step(id + " kills", 10, () -> {
				Mob mob = dummy(2.5);
				Mobs.setMaxHp(mob, 100);
				mob.setHealth(100);
				Damage.deal(mob, player, Hit.trueDamage(1e9).ignoringIFrames());
				Abilities.fire(player, Trigger.PASSIVE, AbilityContext.NONE);
				player.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
			}));
		}
		while (!more.isEmpty()) {
			steps.addFirst(more.pollLast());
		}
	}

	// the keeper

	private static final Method CAST;
	private static final Field MOVE_PHASE;

	static {
		try {
			CAST = BossFight.class.getDeclaredMethod("cast", Move.class, LivingEntity.class);
			CAST.setAccessible(true);
			MOVE_PHASE = Move.class.getDeclaredField("phase");
			MOVE_PHASE.setAccessible(true);
		} catch (ReflectiveOperationException error) {
			throw new IllegalStateException("BossFight changed, this test has to follow: " + error, error);
		}
	}

	private BossFight fight;
	private BlockPos lair;
	private Map<BlockPos, BlockState> before;
	private final Set<UUID> known = new HashSet<>();

	private Map<BlockPos, BlockState> floorNow() {
		Map<BlockPos, BlockState> out = new HashMap<>();
		for (BlockPos at : BlockPos.betweenClosed(lair.offset(-32, -4, -32), lair.offset(32, 30, 32))) {
			out.put(at.immutable(), level.getBlockState(at));
		}
		return out;
	}

	private void stand() {
		player.setGameMode(GameType.SURVIVAL);
		player.teleportTo(level, lair.getX() + 6.5, lair.getY(), lair.getZ() + 0.5, Set.of(), 90, 0, true);
		Damage.heal(player, 1e9);
	}

	private void wake() {
		CopySites.Placed place = sites.nearestBossPlace(sites.arrival().getX(), sites.arrival().getZ());
		lair = place.zone("boss");
		load(lair, 64);
		before = floorNow();
		for (Entity each : level.getEntitiesOfClass(Entity.class, new AABB(lair).inflate(90), each -> !(each instanceof Player))) {
			known.add(each.getUUID());
		}
		stand();
		player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.RESISTANCE, -1, 4));
		waitForIt(30);
	}

	private void waitForIt(int tries) {
		steps.addFirst(new Step("waiting for the keeper", 20, () -> {
			fight = BossPlaces.fight(copy);
			stand();
			if (fight != null) {
				log("it woke");
				steps.addFirst(new Step("the keeper", 20, () -> moves(1)));
				steps.addFirst(new Step("the keeper gets up", 100, () -> {
				}));
			} else if (tries > 0) {
				waitForIt(tries - 1);
			} else {
				bug("the keeper did not wake for somebody on its floor");
				fight = BossPlaces.start(copy, level, Vec3.atBottomCenterOf(lair));
				steps.addFirst(new Step("the keeper", 100, () -> moves(1)));
			}
		}));
	}

	private boolean over() {
		return BossPlaces.fight(copy) != fight;
	}

	/** Every move the keeper has in this phase, one after another, and then blows until the next phase or the end. */
	private void moves(int phase) {
		if (over()) {
			after();
			return;
		}
		List<Step> casts = new ArrayList<>();
		for (Move move : fight.moves()) {
			int from;
			try {
				from = MOVE_PHASE.getInt(move);
			} catch (IllegalAccessException error) {
				throw new IllegalStateException(error);
			}
			if (from <= phase) {
				casts.add(new Step(move.name() + " in phase " + phase, 90, () -> {
					if (over()) {
						return;
					}
					stand();
					try {
						CAST.invoke(fight, move, player);
						log("cast " + move.name() + " in phase " + phase);
					} catch (InvocationTargetException error) {
						throw new IllegalStateException(move.name() + " threw " + error.getCause(), error.getCause());
					} catch (IllegalAccessException error) {
						throw new IllegalStateException(error);
					}
				}));
			}
		}
		casts.add(new Step("blows in phase " + phase, 1, () -> blows(phase, 400)));
		for (int i = casts.size() - 1; i >= 0; i--) {
			steps.addFirst(casts.get(i));
		}
	}

	private void blows(int phase, int left) {
		if (over()) {
			after();
			return;
		}
		if (fight.phase() > phase) {
			log("phase " + fight.phase() + " began with " + Math.round(100 * fight.boss().getHealth() / fight.boss().getMaxHealth()) + "% left");
			steps.addFirst(new Step("the next phase", 1, () -> moves(fight.phase())));
			steps.addFirst(new Step("the phase begins", 80, this::stand));
			return;
		}
		if (left <= 0) {
			bug("the keeper is still up after 400 blows in phase " + phase);
			fight.stop("&7test");
			after();
			return;
		}
		stand();
		Damage.deal(fight.boss(), player, Hit.trueDamage(Vitals.maxHp(fight.boss()) * 0.03).ignoringIFrames());
		steps.addFirst(new Step("blows in phase " + phase, 6, () -> blows(phase, left - 1)));
	}

	private void after() {
		log("the fight is over");
		steps.addFirst(new Step("after the fight", 1, () -> {
			if (BossPlaces.fight(copy) != null) {
				bug("the fight is still listed ten seconds after it ended");
			}
			if (!CopyLog.hasBeaten(player, copy)) {
				bug("the win was not written down");
			}
			Map<String, Integer> left = new HashMap<>();
			for (Entity each : level.getEntitiesOfClass(Entity.class, new AABB(lair).inflate(90), each -> each.isAlive() && !(each instanceof Player) && !(each instanceof ItemEntity) && !known.contains(each.getUUID()))) {
				if (each instanceof Display || each instanceof Mob) {
					left.merge(BuiltInRegistries.ENTITY_TYPE.getKey(each.getType()).getPath() + (each.getCustomName() == null ? "" : " " + each.getCustomName().getString()), 1, Integer::sum);
				}
			}
			log("left behind: " + left);
			Map<BlockPos, BlockState> now = floorNow();
			Map<String, Integer> changes = new HashMap<>();
			BlockPos first = null;
			for (Map.Entry<BlockPos, BlockState> each : before.entrySet()) {
				BlockState is = now.get(each.getKey());
				if (is != each.getValue()) {
					changes.merge(name(each.getValue()) + " became " + name(is), 1, Integer::sum);
					first = first == null ? each.getKey() : first;
				}
			}
			log("changed blocks: " + changes + (first == null ? "" : " the first at " + first.toShortString()));
			CopySites.Placed place = sites.nearestBossPlace(sites.arrival().getX(), sites.arrival().getZ());
			log("the way down at " + place.zone("tunnel").toShortString() + " is " + name(level.getBlockState(place.zone("tunnel"))) + " on " + name(level.getBlockState(place.zone("tunnel").below())));
		}));
		steps.addFirst(new Step("the dust settles", 200, () -> {
		}));
	}
}
