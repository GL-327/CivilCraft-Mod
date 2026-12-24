package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.piece.HaulWay;
import com.civilcraft.world.copies.piece.Pyramid;
import com.civilcraft.world.copies.piece.PyramidInside;
import com.civilcraft.world.copies.piece.PyramidLand;
import com.civilcraft.world.copies.piece.PyramidTop;
import com.civilcraft.world.structure.SiteLoot;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundAddEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.entity.SignTextSlot;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Laying courses in F11. Loaded sledges stand on the ramps. Whoever clicks one with nothing in their hands has its rope, walks, and it
 * comes after them, faster while everything leans up the ramp and hardly at all while it leans down. Crouching holds it, a post takes the
 * rope for good, and a sledge nobody holds runs back to where it stood as soon as down is behind it. At the top the stone goes on a stack
 * by the edge. Every fourth stone is a course, every course opens a sealed store under the pyramid, and what everybody has laid is kept
 * for good and can be read on the board at the camp. There is no last one.
 */
final class Courses {
	/** What the copy keeps, for everybody and for good. */
	static final class Book {
		/** Stones brought up each ramp. */
		int[] stones = new int[4];
		/** How many each person has laid, and what they are called. */
		Map<String, Integer> laid = new HashMap<>();
		Map<String, String> called = new HashMap<>();
		/** Who laid the stones of the last courses, by the number of the course, a name for each stone. */
		Map<Integer, List<String>> hands = new HashMap<>();
		/** Sledges that are away, by ramp and number, and when each may stand there again in seconds since 1970. */
		Map<String, Long> away = new HashMap<>();
		List<Tied> tied = new ArrayList<>();
		/** For which course each store was filled last. */
		Map<Integer, Integer> filled = new HashMap<>();
	}

	/** A sledge somebody tied to a post on the way. */
	static final class Tied {
		int ramp, sledge;
		double at;
		long until;
	}

	private static final JsonStore<Book> BOOK = JsonStore.open("pyramid.json", Book.class, Book::new);
	/** How many courses a store stays open for, and how long a sledge that was used stays away, in seconds. */
	static final int OPEN = 12;
	private static final long AWAY = 20 * 60;
	/** Half the length of a sledge, how long the rope is and how far anybody gets from it before it slips through their hands. */
	private static final double FRONT = 4, ROPE = 4.5, LOST = 15;
	/** Blocks a tick somebody hauls alone on the level. */
	private static final double PACE = 0.2;
	private static final int MOST = 8;
	private static final Map<ServerLevel, Courses> OF = new HashMap<>();

	private final ServerLevel level;
	private PyramidLand land;
	private Pyramid pyramid;
	private final List<Haul> hauls = new ArrayList<>();
	private @Nullable Loads loads;

	/** A stone on its way. */
	private final class Haul {
		final int ramp, sledge;
		final HaulWay way;
		final double begin;
		final Map<UUID, Map<BlockPos, BlockState>> plain = new HashMap<>();
		double s, speed, aside;
		@Nullable UUID by;
		Scene scene;
		DisplayElement load, left, right;
		int alone, age;

		Haul(int ramp, int sledge, double s, double aside, UUID by) {
			this.ramp = ramp;
			this.sledge = sledge;
			this.way = new HaulWay(ramp, PyramidTop.stackOf(book().stones[ramp]));
			this.begin = HaulWay.begin(Pyramid.along(sledge));
			this.s = s;
			this.aside = aside;
			this.by = by;
		}

		/** The middle of the sledge on the ground, from the middle of the pyramid. */
		Vec3 here() {
			Vec3 at = way.at(s), along = way.way(s);
			return at.add(-along.z * aside, 0, along.x * aside);
		}
	}

	private Courses(ServerLevel level) {
		this.level = level;
	}

	static Book book() {
		return BOOK.get();
	}

	/** How many courses are laid. */
	static int laid() {
		int all = 0;
		for (int stones : book().stones) {
			all += stones;
		}
		return all / PyramidTop.LAYER;
	}

	static Courses wake(ServerLevel level, PyramidLand land) {
		Courses courses = OF.computeIfAbsent(level, Courses::new);
		courses.land = land;
		courses.pyramid = land.pyramid;
		if (courses.loads == null) {
			courses.loads = new Loads(level, land);
		}
		return courses;
	}

	static @Nullable Courses of(ServerLevel level) {
		return OF.get(level);
	}

	static void forget(ServerLevel level) {
		Courses gone = OF.remove(level);
		if (gone != null) {
			List.copyOf(gone.hauls).forEach(gone::back);
			if (gone.loads != null) {
				gone.loads.close();
			}
		}
	}

	private static long seconds() {
		return System.currentTimeMillis() / 1000;
	}

	// taking a rope

	/** A click on a block of the pyramid. True when it was a sledge or a post for somebody with a rope. */
	boolean click(ServerPlayer player, BlockPos at) {
		Haul mine = of(player);
		if (mine != null) {
			return post(level.getBlockState(at)) && tie(player, mine);
		}
		for (Tied tied : book().tied) {
			if (blocks(tied).containsKey(at)) {
				if (hands(player)) {
					book().tied.remove(tied);
					clear(blocks(tied).keySet());
					start(player, new Haul(tied.ramp, tied.sledge, tied.at, 0, player.getUUID()));
				}
				return true;
			}
		}
		int[] sledge = pyramid.sledgeAt(at);
		if (sledge == null || level.getBlockState(at).isAir()) {
			return false;
		}
		if (sledge[0] == 0 && sledge[1] == Pyramid.CAMP_SLEDGE) {
			Txt.actionBar(player, "&7This one is theirs. They tied it off, and it is a very good knot.");
			return true;
		}
		if (hands(player)) {
			clear(standing(sledge[0], sledge[1]));
			book().away.put(sledge[0] + ":" + sledge[1], seconds() + AWAY);
			BOOK.markDirty();
			start(player, new Haul(sledge[0], sledge[1], HaulWay.begin(Pyramid.along(sledge[1])), Pyramid.WAITING - Pyramid.GOING, player.getUUID()));
		}
		return true;
	}

	private static boolean post(BlockState state) {
		return (state.is(Blocks.STRIPPED_OAK_LOG) || state.is(Blocks.STRIPPED_SPRUCE_LOG)) && state.getValue(RotatedPillarBlock.AXIS) == Direction.Axis.Y;
	}

	private boolean hands(ServerPlayer player) {
		if (!player.getMainHandItem().isEmpty()) {
			Txt.actionBar(player, "&7You need both hands for that rope.");
			return false;
		}
		if (hauls.size() >= MOST) {
			Txt.actionBar(player, "&7There are enough of them on the way up.");
			return false;
		}
		return true;
	}

	private @Nullable Haul of(ServerPlayer player) {
		return hauls.stream().filter(haul -> player.getUUID().equals(haul.by)).findFirst().orElse(null);
	}

	/** Whether somebody has a rope in their hands. */
	boolean hauls(ServerPlayer player) {
		return of(player) != null;
	}

	private void start(ServerPlayer player, Haul haul) {
		hauls.add(haul);
		Vec3 at = world(haul.here());
		haul.scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, 3);
		haul.load = haul.scene.add(Displays.viewRange(Displays.skyLit(Displays.item(PlumbSight.stack(pyramid.white(haul.ramp, haul.sledge) ? "sledge" : "sledge_rough", 0xFFFFFF), place(haul))), 4));
		haul.left = haul.scene.add(Displays.skyLit(Displays.block(Blk.of("brown_wool"), Xf.identity().scale(0.001f))));
		haul.right = haul.scene.add(Displays.skyLit(Displays.block(Blk.of("brown_wool"), Xf.identity().scale(0.001f))));
		haul.scene.start();
		Txt.actionBar(player, "&6You have the rope. &fWalk&7, &fcrouch &7to hold it, click a &fpost &7to tie it off. Take anything in your hand and you let go.");
		Acts.sound(level, at, "item.armor.equip_leather", 1.4, 0.6);
		Acts.sound(level, at, "block.grindstone.use", 0.7, 0.5);
	}

	private boolean tie(ServerPlayer player, Haul haul) {
		if (!haul.way.climbs(haul.s) || Math.abs(haul.aside) > 0.5 || !haul.way.climbs(haul.s + 6) || !haul.way.climbs(Math.max(0, haul.s - 6))) {
			Txt.actionBar(player, "&7Not here. On the level it would only turn round the post.");
			return true;
		}
		Tied tied = new Tied();
		tied.ramp = haul.ramp;
		tied.sledge = haul.sledge;
		tied.at = Math.round(haul.s);
		tied.until = seconds() + AWAY;
		book().tied.add(tied);
		BOOK.markDirty();
		end(haul);
		blocks(tied).forEach((at, state) -> level.setBlock(at, state, Block.UPDATE_CLIENTS));
		Txt.actionBar(player, "&6Tied off. &7It stands here whichever way down goes. Click it when you want it again.");
		Acts.sound(level, player.position(), "item.lead.tied", 1.6, 0.6);
		return true;
	}

	// every tick

	void tick(long now) {
		for (Haul haul : List.copyOf(hauls)) {
			pull(haul);
		}
		if (loads != null) {
			loads.tick(now);
		}
		if (now % 20 == 7) {
			doors();
			board();
			returning();
		}
	}

	private void pull(Haul haul) {
		haul.age++;
		ServerPlayer player = haul.by == null || !(level.getPlayerByUUID(haul.by) instanceof ServerPlayer who) || !who.isAlive() || who.isSpectator() ? null : who;
		Vec3 here = haul.here(), way = haul.way.way(haul.s), front = world(here.add(way.scale(FRONT)));
		if (player != null && (!player.getMainHandItem().isEmpty() || player.position().distanceTo(front) > LOST)) {
			Txt.actionBar(player, haul.way.climbs(haul.s) ? "&cYou let go of the rope. &7It runs back as soon as down is behind it." : "&7You let go of the rope.");
			player = null;
		}
		haul.by = player == null ? null : player.getUUID();
		haul.alone = player == null ? haul.alone + 1 : 0;
		if (haul.alone > 1300) {
			back(haul);
			return;
		}
		Vec3 lean = PlumbLine.at(level, world(here));
		double with = lean.x * way.x + lean.z * way.z, wants = 0, slack = 0;
		boolean climbs = haul.way.climbs(haul.s), holds = player != null && player.isShiftKeyDown();
		if (player != null && !holds) {
			slack = haul.way.nearest(local(player.position()), haul.s - 6, haul.s + FRONT + LOST) - haul.s - FRONT;
			if (slack > ROPE - 1.5) {
				wants = Math.max(0.03, PACE * (1 + 0.8 * with) * (1 + 0.5 * helpers(haul, player)));
			}
		}
		// It leans on its runners. On a ramp a little of that is always down it.
		double force = with - (climbs ? 0.15 : 0);
		if (!holds) {
			if (force > 0.4) {
				wants = Math.max(wants, (force - 0.4) * 0.34);
			} else if (force < -0.38 && wants < 0.05) {
				wants = (force + 0.38) * (player == null ? 0.55 : 0.2);
			}
		}
		haul.speed = holds ? 0 : haul.speed + Math.clamp(wants - haul.speed, -0.03, 0.02);
		double s = Math.max(haul.begin, haul.s + haul.speed), aside = haul.speed > 0 ? Math.max(0, haul.aside - haul.speed * 0.8) : haul.s < haul.begin + 18 && player == null ? Math.min(Pyramid.WAITING - Pyramid.GOING, haul.aside - haul.speed * 0.8) : haul.aside;
		boolean moves = Math.abs(s - haul.s) > 0.01;
		haul.s = s;
		haul.aside = aside;
		if (s >= haul.way.length() && player != null) {
			set(haul, player);
			return;
		}
		if (s <= haul.begin && player == null && haul.speed <= 0) {
			back(haul);
			return;
		}
		if (haul.age % 2 == 0) {
			show(haul, player);
		}
		if (moves && haul.age % 9 == 0) {
			Acts.sound(level, front, haul.age % 27 == 0 ? "block.wood.step" : "block.grindstone.use", Math.min(1, 0.25 + Math.abs(haul.speed) * 2), 0.5 + 0.2 * Math.abs(haul.speed));
			level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("packed_mud")), front.x, front.y + 0.2, front.z, 4, 1.6, 0.1, 1.6, 0.02);
		}
		if (player != null && haul.age % 2 == 0) {
			taut(haul, player, front);
		}
		if (haul.speed < -0.12) {
			clearTheWay(haul, player);
		}
		if (haul.age % 5 == 0) {
			plain(haul);
		}
	}

	/** Whoever walks close behind it is pushing. */
	private int helpers(Haul haul, ServerPlayer player) {
		Vec3 back = world(haul.here().subtract(haul.way.way(haul.s).scale(FRONT + 1.5)));
		return Math.min(3, (int) level.players().stream().filter(each -> each != player && !each.isSpectator() && !each.isShiftKeyDown() && each.position().distanceToSqr(back) < 14).count());
	}

	/** Nobody walks away from a stone of thirty tons. At the end of the rope they are pulled up short. */
	private void taut(Haul haul, ServerPlayer player, Vec3 front) {
		Vec3 back = front.subtract(player.position());
		double far = back.length();
		if (far > ROPE + 1.5 && !Viewers.bedrock(player)) {
			player.connection.send(new ClientboundAddEntityMotionPacket(player.getId(), back.multiply(1, 0, 1).normalize().scale(Math.min(0.16, (far - ROPE - 1.5) * 0.07))));
		}
	}

	/** A stone that runs back takes nobody with it. It pushes them aside, to the side with the wall, and says so before that. */
	private void clearTheWay(Haul haul, @Nullable ServerPlayer puller) {
		Vec3 way = haul.way.way(haul.s), inner = new Vec3(-way.z, 0, way.x), back = world(haul.here().subtract(way.scale(FRONT)));
		for (ServerPlayer each : level.players()) {
			if (each == puller || each.isSpectator()) {
				continue;
			}
			double far = back.subtract(each.position()).dot(way), off = Math.abs(back.subtract(each.position()).dot(inner));
			if (off < 4 && far > -FRONT * 2 && far < 24 && Math.abs(each.getY() - back.y) < 6) {
				if (far > 3 && Acts.every(each, "pyramid_runs", 3)) {
					Txt.actionBar(each, "&cA stone is coming down the ramp.");
					Acts.sound(each, "block.grindstone.use", 1.6, 0.5);
				} else if (far <= 3) {
					each.connection.send(new ClientboundAddEntityMotionPacket(each.getId(), inner.scale(0.5).add(0, 0.2, 0)));
				}
			}
		}
	}

	// what it looks like

	private Xf place(Haul haul) {
		Vec3 way = haul.way.way(haul.s), at = world(haul.here()).subtract(haul.scene.pos());
		return Xf.at(at.x, at.y + 0.02, at.z).heading(way.x, way.y, way.z).scale(3.2f);
	}

	private void show(Haul haul, @Nullable ServerPlayer player) {
		haul.scene.tween(haul.load, place(haul), 3);
		Vec3 way = haul.way.way(haul.s), side = new Vec3(-way.z, 0, way.x), front = world(haul.here().add(way.scale(FRONT))).add(0, 0.7, 0);
		Vec3 hand = player == null ? null : player.position().add(0, player.isShiftKeyDown() ? 0.7 : 1.0, 0);
		rope(haul, haul.left, front.add(side.scale(1.3)), hand == null ? front.add(side.scale(1.2)).add(way.scale(6)).add(0, -0.6, 0) : hand);
		rope(haul, haul.right, front.add(side.scale(-1.3)), hand == null ? front.add(side.scale(-1.2)).add(way.scale(6)).add(0, -0.6, 0) : hand);
	}

	private static void rope(Haul haul, DisplayElement part, Vec3 from, Vec3 to) {
		Vec3 way = to.subtract(from);
		haul.scene.tween(part, Xf.at(from.add(way.scale(0.5)).subtract(haul.scene.pos())).aim(way.x, way.y, way.z).scale(0.11f, 0.11f, (float) way.length()).centered(), 3);
	}

	/** For somebody who sees no displays the stone comes up in blocks, a step at a time. */
	private void plain(Haul haul) {
		Map<BlockPos, BlockState> now = null;
		for (ServerPlayer viewer : level.players()) {
			if (!Viewers.bedrock(viewer)) {
				continue;
			}
			Map<BlockPos, BlockState> seen = haul.plain.computeIfAbsent(viewer.getUUID(), id -> new HashMap<>());
			boolean near = viewer.position().distanceToSqr(world(haul.here())) < 70 * 70;
			if (near && now == null) {
				now = blocks(haul.ramp, haul.sledge, haul.way, haul.s, haul.aside);
			}
			Map<BlockPos, BlockState> want = near ? now : Map.of();
			seen.keySet().removeIf(at -> {
				if (want.containsKey(at)) {
					return false;
				}
				viewer.connection.send(new ClientboundBlockUpdatePacket(at, level.getBlockState(at)));
				return true;
			});
			want.forEach((at, state) -> {
				if (state != seen.put(at, state)) {
					viewer.connection.send(new ClientboundBlockUpdatePacket(at, state));
				}
			});
		}
	}

	private void end(Haul haul) {
		hauls.remove(haul);
		haul.scene.stop();
		haul.plain.forEach((id, seen) -> {
			if (level.getPlayerByUUID(id) instanceof ServerPlayer viewer) {
				seen.keySet().forEach(at -> viewer.connection.send(new ClientboundBlockUpdatePacket(at, level.getBlockState(at))));
			}
		});
	}

	// sledges that stand still

	/** The blocks of a loaded sledge that stands at a place on the way. It goes straight along one axis, since blocks do not turn. */
	private Map<BlockPos, BlockState> blocks(int ramp, int sledge, HaulWay way, double s, double aside) {
		Vec3 along = way.way(s), at = way.at(s).add(-along.z * aside, 0, along.x * aside);
		boolean z = Math.abs(along.z) > Math.abs(along.x);
		int step = (z ? along.z : along.x) > 0 ? 1 : -1, floor = (int) Math.ceil(way.at(s + FRONT).y - 0.01), cx = (int) Math.floor(at.x), cz = (int) Math.floor(at.z);
		BlockState runner = Blk.of("stripped_oak_log[axis=" + (z ? "z" : "x") + "]"), cross = Blk.of("stripped_oak_log[axis=" + (z ? "x" : "z") + "]"), stone = pyramid.white(ramp, sledge) ? Blk.of("cc:pyramid_casing") : Blk.of("cc:pyramid_core");
		Map<BlockPos, BlockState> all = new HashMap<>();
		for (int u = 0; u < 8; u++) {
			for (int v = 0; v < 5; v++) {
				int out = (u - 4) * step, x = cx + (z ? v - 2 : out), dz = cz + (z ? out : v - 2);
				boolean side = v == 0 || v == 4;
				if (side || u == 1 || u == 6) {
					all.put(pyramid.at(x, floor + 1, dz), side ? runner : cross);
				}
				for (int h = (pyramid.walk(land.x + x, land.z + dz) + 1) / 2 + 1; h <= floor; h++) {
					all.put(pyramid.at(x, h, dz), runner);
				}
				if (u >= 1 && u <= 5) {
					for (int h = 2; h <= 4; h++) {
						all.put(pyramid.at(x, floor + h, dz), u == 5 && v == 2 && h == 3 ? Blk.of("cc:pyramid_marked") : stone);
					}
				}
			}
		}
		return all;
	}

	private Map<BlockPos, BlockState> blocks(Tied tied) {
		return blocks(tied.ramp, tied.sledge, new HaulWay(tied.ramp, 0), tied.at, 0);
	}

	/** Every block a sledge at its own place and its ropes may be made of. */
	private List<BlockPos> standing(int ramp, int k) {
		List<BlockPos> all = new ArrayList<>();
		for (int u = -4; u < 20; u++) {
			for (int v = 0; v < 5; v++) {
				int[] at = Pyramid.onSledge(ramp, k, u, v);
				int walk = pyramid.walk(land.x + at[0], land.z + at[1]) / 2;
				for (int h = walk; h <= walk + 7; h++) {
					all.add(pyramid.at(at[0], h, at[1]));
				}
			}
		}
		return all;
	}

	/** Puts the bare ramp back at some blocks. */
	private void clear(Iterable<BlockPos> blocks) {
		lay(blocks, true);
	}

	private void lay(Iterable<BlockPos> blocks, boolean bare) {
		Map<Long, Column> columns = new HashMap<>();
		int low = PyramidLand.BASE - 4;
		for (BlockPos at : blocks) {
			Column column = columns.computeIfAbsent((long) at.getX() << 32 | at.getZ() & 0xffffffffL, key -> {
				Column made = new Column(low, Pyramid.TOP + 80);
				made.x = at.getX();
				made.z = at.getZ();
				made.clear();
				if (bare) {
					pyramid.bare(made);
				} else {
					pyramid.whole(made);
				}
				return made;
			});
			if (level.isLoaded(at) && level.getBlockState(at) != column.get(at.getY())) {
				level.setBlock(at.immutable(), column.get(at.getY()), Block.UPDATE_CLIENTS);
			}
		}
	}

	/** The stone is where it was. Where the ramp is not loaded it will be, once it is. */
	private void back(Haul haul) {
		end(haul);
		Vec3 at = world(haul.way.at(haul.begin));
		if (level.isLoaded(BlockPos.containing(at))) {
			book().away.remove(haul.ramp + ":" + haul.sledge);
			lay(standing(haul.ramp, haul.sledge), false);
			Acts.sound(level, at, "block.wood.place", 1.8, 0.5);
		} else {
			book().away.put(haul.ramp + ":" + haul.sledge, 0L);
		}
		BOOK.markDirty();
	}

	/** Once a sledge has been away for long enough and nobody looks, there is a stone on the ramp again. So it is with one that was tied and left. */
	private void returning() {
		long now = seconds();
		Book book = book();
		for (Iterator<Tied> it = book.tied.iterator(); it.hasNext(); ) {
			Tied tied = it.next();
			if (now > tied.until && nobody(world(new HaulWay(tied.ramp, 0).at(tied.at)), 40)) {
				clear(blocks(tied).keySet());
				book.away.put(tied.ramp + ":" + tied.sledge, 0L);
				it.remove();
				BOOK.markDirty();
			}
		}
		for (Iterator<Map.Entry<String, Long>> it = book.away.entrySet().iterator(); it.hasNext(); ) {
			Map.Entry<String, Long> each = it.next();
			int ramp = each.getKey().charAt(0) - '0', k = Integer.parseInt(each.getKey().substring(2));
			if (now < each.getValue() || hauls.stream().anyMatch(haul -> haul.ramp == ramp && haul.sledge == k) || book.tied.stream().anyMatch(tied -> tied.ramp == ramp && tied.sledge == k)) {
				continue;
			}
			Vec3 at = world(new HaulWay(ramp, 0).at(HaulWay.begin(Pyramid.along(k))));
			if (level.isLoaded(BlockPos.containing(at)) && nobody(at, 40)) {
				lay(standing(ramp, k), false);
				it.remove();
				BOOK.markDirty();
			}
		}
	}

	private boolean nobody(Vec3 at, double within) {
		return level.players().stream().noneMatch(each -> each.position().distanceToSqr(at) < within * within);
	}

	// setting it

	private void set(Haul haul, ServerPlayer player) {
		Book book = book();
		int stone = book.stones[haul.ramp], bottom = PyramidTop.bottom(stone), before = laid();
		// It lies half a block behind the middle of its sledge and looks up the way.
		Vec3 way = haul.way.way(haul.s), from = world(haul.here().subtract(way.scale(0.5))).add(0, 1, 0);
		end(haul);
		if (stone >= PyramidTop.HOLDS && stone % (PyramidTop.LAYERS * PyramidTop.LAYER) == 0) {
			// Room for the next one. Where the old stack went nobody has asked.
			for (int[] at : PyramidTop.columns(haul.ramp, PyramidTop.stackOf(stone))) {
				for (int h = 0; h < PyramidTop.LAYERS * PyramidTop.STONE_HIGH; h++) {
					level.setBlock(pyramid.at(at[0], Pyramid.TOP + 1 + h, at[1]), Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
				}
			}
		}
		book.stones[haul.ramp]++;
		String id = player.getUUID().toString();
		book.laid.merge(id, 1, Integer::sum);
		book.called.put(id, player.getPlainTextName());
		book.hands.computeIfAbsent(before + 1, key -> new ArrayList<>()).add(player.getPlainTextName());
		book.hands.keySet().removeIf(course -> course < before - OPEN - 2);
		BOOK.markDirty();
		Map<BlockPos, BlockState> blocks = pyramid.field().laid(haul.ramp, stone);
		double x = blocks.keySet().stream().mapToInt(BlockPos::getX).average().orElse(0) + 0.5, z = blocks.keySet().stream().mapToInt(BlockPos::getZ).average().orElse(0) + 0.5;
		Vec3 to = world(new Vec3(x, bottom - 1, z));
		BlockState block = pyramid.field().stone(haul.ramp, stone);
		Scene scene = Scene.at(level, to).budget(SceneVfx.Kind.COSMETIC, 1);
		Vec3 off = from.subtract(to), over = new Vec3(off.x, 0.8, off.z);
		Function<Vec3, Xf> held = at -> Xf.at(at).heading(way.x, 0, way.z).scale(3.2f);
		var lifted = scene.add(Displays.viewRange(Displays.skyLit(Displays.item(PlumbSight.stack(block.is(Blk.of("cc:pyramid_core").getBlock()) ? "stone_rough" : "stone", 0xFFFFFF), held.apply(off))), 3));
		scene.at(2, () -> scene.tween(lifted, held.apply(over), 26));
		scene.at(29, () -> scene.tween(lifted, held.apply(new Vec3(0, 0.8, 0)), 18));
		scene.at(48, () -> scene.tween(lifted, held.apply(Vec3.ZERO), 5));
		boolean course = laid() > before;
		scene.at(54, () -> lower(player, blocks, to, course ? before + 1 : 0));
		scene.lifetime(56).start();
		Acts.sound(level, from, "block.chain.place", 1.6, 0.5);
		if (!course) {
			int missing = PyramidTop.LAYER - total() % PyramidTop.LAYER;
			Txt.actionBar(player, "&6It is on its way up. &7" + (missing == 1 ? "One more stone" : missing + " more stones") + " and course " + (before + 1) + " is laid.");
		}
	}

	private static int total() {
		int all = 0;
		for (int stones : book().stones) {
			all += stones;
		}
		return all;
	}

	/** It comes down where it belongs. {@code now} is the course that is laid with it, or 0 when there are stones missing yet. */
	private void lower(ServerPlayer player, Map<BlockPos, BlockState> blocks, Vec3 to, int now) {
		blocks.forEach((at, state) -> level.setBlock(pyramid.at(at.getX(), at.getY(), at.getZ()), state, Block.UPDATE_CLIENTS));
		for (ServerPlayer each : level.players()) {
			if (Math.abs(each.getX() - to.x) < 3.3 && Math.abs(each.getZ() - to.z) < 3.3 && each.getY() > to.y - 1 && each.getY() < to.y + 3) {
				each.teleportTo(each.getX(), to.y + PyramidTop.STONE_HIGH + 0.1, each.getZ());
			}
		}
		level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:pyramid_sand")), to.x, to.y + 0.2, to.z, 90, 2.6, 0.1, 2.6, 0.12);
		Acts.sound(level, to, "block.deepslate.place", 2.4, 0.5);
		Acts.sound(level, to, "entity.iron_golem.step", 2.0, 0.5);
		if (now == 0) {
			return;
		}
		int store = Math.floorMod(now - 1, PyramidInside.STORES);
		List<String> hands = book().hands.getOrDefault(now, List.of()).stream().distinct().toList();
		for (ServerPlayer each : level.players()) {
			Txt.send(each, "&6Course " + now + " is laid. &7Laid by " + String.join(" and ", hands) + ". Down in the street under the pyramid door " + (store + 1) + " has opened.");
			Acts.sound(each, "block.vault.open_shutter", 1.4, 0.5);
			Acts.sound(each, "block.bell.resonate", 0.8, 0.6);
		}
		Txt.actionBar(player, "&6Course " + now + ". &7It is still not finished.");
	}

	// the stores

	/** The course a store stands open for, or 0 when it is shut. */
	static int openFor(int store) {
		int laid = laid(), last = laid - Math.floorMod(laid - 1 - store, PyramidInside.STORES);
		return laid > 0 && last > 0 && laid - last < OPEN ? last : 0;
	}

	/** What is painted over the door of a store. */
	static @Nullable Component words(int store) {
		int course = openFor(store);
		return course == 0 ? null : Component.literal("COURSE " + course + "\n" + String.join("\n", book().hands.getOrDefault(course, List.of()).stream().distinct().toList()));
	}

	/** Opens and shuts the stores near people. A door that ought to be open is still shut until somebody comes along the street, so they see it go. */
	private void doors() {
		for (ServerPlayer player : level.players()) {
			Vec3 at = local(player.position());
			if (Math.abs(at.x) > 26 || at.y > 14 || at.z < PyramidInside.STREET_END - 10 || at.z > PyramidInside.DOOR + 20) {
				continue;
			}
			for (int store = 0; store < PyramidInside.STORES; store++) {
				BlockPos door = pyramid.inside().storeDoor(store);
				double far = Vec3.atCenterOf(door).distanceTo(player.position());
				if (far > 34 || !level.isLoaded(door)) {
					continue;
				}
				int course = openFor(store);
				boolean open = level.getBlockState(door).isAir();
				if (course > 0 && !open && far < 22) {
					open(store, course);
				} else if (course > 0 && open && book().filled.getOrDefault(store, 0) != course && nobody(Vec3.atCenterOf(door), 12)) {
					fill(store, course);
				} else if (course == 0 && open && nobody(Vec3.atCenterOf(door), 16)) {
					shut(store);
				}
			}
		}
	}

	private void open(int store, int course) {
		BlockPos[] box = pyramid.inside().storePlug(store);
		fill(store, course);
		Vec3 middle = Vec3.atCenterOf(pyramid.inside().storeDoor(store));
		int high = box[1].getY() - box[0].getY();
		for (int row = high; row >= 0; row--) {
			int y = box[0].getY() + row;
			Tasks.later(8 + (high - row) * 7, () -> {
				for (BlockPos at : BlockPos.betweenClosed(new BlockPos(box[0].getX(), y, box[0].getZ()), new BlockPos(box[1].getX(), y, box[1].getZ()))) {
					level.setBlock(at.immutable(), Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
				}
				level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:pyramid_core")), middle.x, y + 0.5, middle.z, 26, 0.9, 0.3, 0.9, 0.05);
				Acts.sound(level, middle, "block.deepslate.break", 1.6, 0.5);
			});
		}
		Acts.sound(level, middle, "block.vault.open_shutter", 1.8, 0.5);
	}

	private void fill(int store, int course) {
		BlockPos[] box = pyramid.inside().storeBox(store);
		lay(BlockPos.betweenClosed(box[0], box[1]), false);
		for (BlockPos at : BlockPos.betweenClosed(box[0], box[1])) {
			if (level.getBlockEntity(at) instanceof Container inside) {
				inside.clearContent();
				SiteLoot.fill(inside, "pyramid_store", "pyramid_store", level.getRandom());
			}
		}
		book().filled.put(store, course);
		BOOK.markDirty();
	}

	private void shut(int store) {
		BlockPos[] plug = pyramid.inside().storePlug(store);
		lay(BlockPos.betweenClosed(plug[0], plug[1]), false);
		Acts.sound(level, Vec3.atCenterOf(pyramid.inside().storeDoor(store)), "block.vault.close_shutter", 1.8, 0.5);
	}

	// the board

	/** What the board at the camp says: seven signs above with how far it has got, seven below with who has carried most. */
	static String[] lines() {
		Book book = book();
		int laid = laid(), stones = total(), high = Pyramid.TOP + laid * Pyramid.RISE, tip = Pyramid.HALF * Pyramid.RISE / Pyramid.RUN;
		List<Map.Entry<String, Integer>> most = book.laid.entrySet().stream().sorted(Map.Entry.<String, Integer>comparingByValue(Comparator.reverseOrder()).thenComparing(Map.Entry.comparingByKey())).limit(7).toList();
		String[] all = new String[14];
		all[0] = "COURSES LAID\n\n" + laid;
		all[1] = "STONES\nBROUGHT UP\n" + stones;
		all[2] = "IT STANDS\n" + high + "\nBLOCKS HIGH";
		all[3] = "THE PLAN SAYS\n" + tip + "\n" + (high < tip ? "TO THE TIP" : "WE WENT PAST\nTHAT");
		all[4] = "NEXT COURSE\n" + (PyramidTop.LAYER - stones % PyramidTop.LAYER) + "\nSTONES SHORT";
		all[5] = laid == 0 ? "DOORS OPEN\n\nNONE" : "DOORS OPEN\n" + Math.min(laid, OPEN) + " OF " + PyramidInside.STORES;
		all[6] = "FINISHED\n\nNOT YET";
		for (int i = 0; i < 7; i++) {
			all[7 + i] = i < most.size() ? book.called.getOrDefault(most.get(i).getKey(), "?") + "\n\n" + most.get(i).getValue() + (most.get(i).getValue() == 1 ? " STONE" : " STONES") : i == 0 ? "NOBODY YET\n\nTAKE A ROPE" : "";
		}
		return all;
	}

	private void board() {
		List<BlockPos> signs = pyramid.camp().signs();
		if (nobody(Vec3.atCenterOf(signs.getFirst()), 48) || !level.isLoaded(signs.getFirst())) {
			return;
		}
		String[] want = lines();
		for (int i = 0; i < signs.size(); i++) {
			if (level.getBlockEntity(signs.get(i)) instanceof SignBlockEntity sign) {
				List<Component> words = new ArrayList<>();
				String[] rows = want[i].split("\n", -1);
				for (int row = 0; row < SignText.LINES; row++) {
					words.add(Component.literal(row < rows.length ? rows[row] : ""));
				}
				SignText text = new SignText(words, words, i < 7 ? DyeColor.RED : DyeColor.WHITE, true);
				if (!text.equals(sign.getText(SignTextSlot.FRONT))) {
					sign.setText(text, SignTextSlot.FRONT);
					sign.setWaxed(true);
					sign.setChanged();
					level.sendBlockUpdated(signs.get(i), sign.getBlockState(), sign.getBlockState(), Block.UPDATE_CLIENTS);
				}
			}
		}
	}

	// small helps

	private Vec3 world(Vec3 local) {
		return new Vec3(local.x + land.x, local.y + PyramidLand.BASE + 1, local.z + land.z);
	}

	private Vec3 local(Vec3 world) {
		return new Vec3(world.x - land.x, world.y - PyramidLand.BASE - 1, world.z - land.z);
	}
}
