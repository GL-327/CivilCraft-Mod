package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Tasks;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Archers;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.piece.ClayMan;
import com.civilcraft.world.copies.piece.Heads;
import com.civilcraft.world.copies.piece.SiteHeads;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The Far Bookend: the other half of the pair, four times the size of the rest and facing the other way. It is what everything in the pits
 * is held up by, and it does not move. Each quarter of its health that goes, the ranks along both sides lean further towards the middle, the
 * way books do when one end is taken away, and whoever is under them is squeezed. At half its health it looks round.
 */
final class FarBookend extends CopyBoss {
	private static final int CLAY = 0xC8542E, FELT = 0x5E8C2A, PAPER = 0xEADFC4;
	private static final int[] PAINTS = {0xC03A2C, 0x2E8A6A, 0x6A3C9C, 0x2A2830};
	private static final float SIZE = 4;
	/** How far from the middle of the floor the front ranks kneel. */
	private static final double RANKS = 11;
	/** How far the ranks lean, and how far from the middle somebody can stand without being under them. */
	private static final double[] LEAN = {5, 24, 42, 58}, ROOM = {9.4, 7.4, 6.1, 5.0};

	private final End end;
	private final MobType unfired;
	private final MobType risen;
	/** Along the floor from the keeper, and across it. */
	private final Vec3 along;
	private final Vec3 across;
	private final List<Leaner> ranks = new ArrayList<>();
	private @Nullable Scene scene;
	private @Nullable ClayMan keeper;
	private double look;
	private int lean;
	private boolean lookedRound;
	private long letGo;
	private int ticks;

	/** One of the figures in the front ranks, shown so that he can lean. {@code foot} is null for one who only kneels here during a fight. */
	private static final class Leaner {
		final Vec3 at;
		final @Nullable BlockPos foot;
		final double side;
		final double from;
		final Scene scene;
		final ClayMan man;
		double look;
		long downUntil;

		Leaner(Vec3 at, @Nullable BlockPos foot, double side, double from, Scene scene, ClayMan man, double look) {
			this.at = at;
			this.foot = foot;
			this.side = side;
			this.from = from;
			this.scene = scene;
			this.man = man;
			this.look = look;
		}
	}

	FarBookend(Copy copy, MobType body, MobType unfired, MobType risen, ServerLevel level, Vec3 centre, int participants) {
		super(copy, body, level, centre, participants, rare("ranks_small_archer", 0.06), rare("ranks_red_cord", 0.06));
		this.unfired = unfired;
		this.risen = risen;
		this.end = End.at(copy, centre);
		// He is an even number of blocks wide and the spot he wakes on is one block, so the line between them is half a block off straight.
		Vec3 off = centre.subtract(end.foot);
		this.along = Math.abs(off.x) > Math.abs(off.z) ? new Vec3(Math.signum(off.x), 0, 0) : new Vec3(0, 0, off.z < 0 ? -1 : 1);
		this.across = new Vec3(-along.z, 0, along.x);
		this.look = end.yaw();
		// It never moves, so there is nothing to climb out and nothing to get stuck.
		emerge(0);
		selfMoving();
		basicAttack(pct(8), 1.8);
		move(noBow(), 1.5, 8);
		move(feltSlide(), 1.5, 9);
		move(shelf(), 1.7, 14);
		move(loosePaint(), 1.4, 9);
		move(dominoes().fromPhase(2), 1.4, 13);
		move(stare().fromPhase(3), 1.9, 12);
		phase(0.75, () -> {
			say("&6One end has given a little. The ranks lean in.");
			lean(1);
			call(unfired, 3, 9);
		});
		phase(0.5, () -> {
			say("&6It looks round.");
			lookedRound = true;
			lean(2);
			Acts.sound(level(), end.head(), "block.grindstone.use", 4, 0.5);
			Acts.sound(level(), end.head(), "entity.warden.roar", 3, 0.5);
		});
		phase(0.25, () -> {
			say("&6There is hardly room for a book.");
			lean(3);
			call(risen, 2, 10);
		});
	}

	// where he stands

	/** The end of a pit: the middle of the ground under the keeper, the way he faces in quarters from west and the lowest corner of his body. */
	record End(Vec3 foot, int quarter, @Nullable BlockPos low) {
		static End at(Copy copy, Vec3 centre) {
			if (CopyWorlds.isOpen(copy)) {
				for (CopySites.Placed place : CopyWorlds.sites(copy).bossPlaces()) {
					if (Vec3.atBottomCenterOf(place.zone("boss")).distanceToSqr(centre) < 9) {
						return of(place);
					}
				}
			}
			// Woken by hand somewhere else: there he stands north of the middle.
			return new End(centre.add(0, 0, -20), 1, null);
		}

		static End of(CopySites.Placed place) {
			StructureSpec.Zone box = place.spec().zone("bookend");
			if (box == null) {
				return new End(Vec3.atBottomCenterOf(place.zone("boss")).add(0, 0, -20), 1, null);
			}
			BlockPos a = place.at(box.minX(), box.minY(), box.minZ()), b = place.at(box.maxX(), box.minY(), box.maxZ());
			BlockPos low = new BlockPos(Math.min(a.getX(), b.getX()), a.getY(), Math.min(a.getZ(), b.getZ()));
			// He is drawn facing north.
			return new End(new Vec3((a.getX() + b.getX() + 1) / 2.0, a.getY(), (a.getZ() + b.getZ() + 1) / 2.0), 1 + place.rotation() & 3, low);
		}

		double yaw() {
			return quarter * 90;
		}

		Vec3 head() {
			return foot.add(0, 22, 0);
		}

		/** Puts the body people cannot walk through there or takes it away. It is seen by nobody. */
		void body(ServerLevel level, boolean there) {
			if (low == null || !level.hasChunksAt(low, low.offset(11, 0, 11))) {
				return;
			}
			if (there) {
				// Whoever stands where he is about to be is put down behind him first.
				Vec3 behind = foot.add(quarter == 0 ? 8.5 : quarter == 2 ? -8.5 : 0, 0.1, quarter == 1 ? 8.5 : quarter == 3 ? -8.5 : 0);
				for (ServerPlayer player : level.players()) {
					if (!player.isSpectator() && Math.abs(player.getX() - foot.x) < 6.4 && Math.abs(player.getZ() - foot.z) < 6.4 && player.getY() > foot.y - 1 && player.getY() < foot.y + 24) {
						player.teleportTo(behind.x, behind.y, behind.z);
					}
				}
			}
			for (int x = 0; x < 12; x++) {
				for (int y = 0; y < 24; y++) {
					for (int z = 0; z < 12; z++) {
						if (Archers.cell(x / 4 - 1, y / 4, z / 4 - 1, quarter) != null) {
							BlockPos at = low.offset(x, y, z);
							if (there != Archers.is(level.getBlockState(at))) {
								level.setBlock(at, there ? Archers.solid(y / 4) : Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
							}
						}
					}
				}
			}
		}

		private boolean hollow(ServerLevel level) {
			return low != null && level.hasChunksAt(low, low.offset(11, 0, 11)) && !Archers.is(level.getBlockState(low.offset(5, 1, 5)));
		}
	}

	/** The far bookends that are shown while nobody is fighting them, by where they stand. */
	private static final Map<ServerLevel, Map<BlockPos, Scene>> IDOLS = new HashMap<>();
	private static final int SEEN_FROM = 230;

	/** Shows him at the end of every pit somebody could see him from, and takes him away when nobody can. Called once a second. */
	static void idols(ServerLevel level, CopySites sites) {
		Map<BlockPos, Scene> shown = IDOLS.computeIfAbsent(level, key -> new HashMap<>());
		Map<BlockPos, End> wanted = new HashMap<>();
		for (CopySites.Placed place : sites.bossPlaces()) {
			End end = End.of(place);
			boolean near = level.players().stream().anyMatch(player -> Math.hypot(player.getX() - end.foot.x, player.getZ() - end.foot.z) < SEEN_FROM);
			if (near && !fought(level, end)) {
				wanted.put(BlockPos.containing(end.foot), end);
			}
		}
		for (Iterator<Map.Entry<BlockPos, Scene>> it = shown.entrySet().iterator(); it.hasNext(); ) {
			Map.Entry<BlockPos, Scene> entry = it.next();
			if (!wanted.containsKey(entry.getKey()) || entry.getValue().isEnded()) {
				entry.getValue().stop();
				it.remove();
			}
		}
		wanted.forEach((at, end) -> {
			if (end.hollow(level)) {
				// A fight broke off without anybody to put him back.
				end.body(level, true);
			}
			if (!shown.containsKey(at) && level.getChunkSource().getChunkNow(at.getX() >> 4, at.getZ() >> 4) != null) {
				Scene scene = Scene.at(level, end.foot).budget(SceneVfx.Kind.COSMETIC, 3).javaOnly();
				new ClayMan(scene, Vec3.ZERO, SIZE, end.yaw()).range(4).light(0, 15);
				shown.put(at, scene.start());
			}
		});
	}

	static void forget(ServerLevel level) {
		Map<BlockPos, Scene> shown = IDOLS.remove(level);
		if (shown != null) {
			shown.values().forEach(Scene::stop);
		}
	}

	private static boolean fought(ServerLevel level, End end) {
		for (BossFight fight : BossFight.active()) {
			if (fight instanceof FarBookend far && far.level() == level && far.end.foot.distanceToSqr(end.foot) < 1) {
				return true;
			}
		}
		return false;
	}

	/** Whether a block is part of a far bookend's body. */
	static boolean isBody(CopySites sites, BlockPos at) {
		for (CopySites.Placed place : sites.bossPlaces()) {
			End end = End.of(place);
			if (end.low != null && at.getX() >= end.low.getX() && at.getX() < end.low.getX() + 12 && at.getZ() >= end.low.getZ() && at.getZ() < end.low.getZ() + 12
				&& at.getY() >= end.low.getY() && at.getY() < end.low.getY() + 24) {
				return true;
			}
		}
		return false;
	}

	// what is seen

	@Override
	protected void dress() {
		hideBody(boss());
		boss().setNoAi(true);
		boss().setNoGravity(true);
		boss().teleportTo(end.foot.x, end.foot.y, end.foot.z);
		end.body(level(), false);
		scene = Scene.at(level(), end.foot).budget(SceneVfx.Kind.ESSENTIAL, 3);
		keeper = new ClayMan(scene, Vec3.ZERO, SIZE, end.yaw()).range(4).light(0, 15);
		scene.start();
		Map<BlockPos, Scene> idols = IDOLS.get(level());
		Scene idol = idols == null ? null : idols.remove(BlockPos.containing(end.foot));
		if (idol != null) {
			idol.stop();
		}
		muster();
		after(4, this::hideRanks);
		onCleanup(this::standDown);
	}

	/** The front ranks along both sides: the ones that kneel here anyway, or if there are none, some that only come for the fight. */
	private void muster() {
		List<BlockPos> feet = new ArrayList<>();
		if (CopyWorlds.isOpen(copy) && end.low != null) {
			for (CopySites.Placed place : CopyWorlds.sites(copy).bossPlaces()) {
				if (End.of(place).foot.distanceToSqr(end.foot) < 1) {
					for (BlockPos head : SiteHeads.of(place)) {
						BlockPos foot = head.below(Archers.HEAD_LAYER);
						Vec3 off = Vec3.atBottomCenterOf(foot).subtract(centre());
						if (Math.abs(off.y) < 1.5 && Math.abs(Math.abs(off.dot(across)) - RANKS) < 1.6 && Archers.isLegs(level().getBlockState(foot.above()))) {
							feet.add(foot);
						}
					}
				}
			}
		}
		if (feet.isEmpty()) {
			for (int i = 0; i < 6; i++) {
				for (int side = -1; side <= 1; side += 2) {
					rank(centre().add(along.scale(-16 + i * 8)).add(across.scale(side * RANKS)), null);
				}
			}
		} else {
			feet.forEach(foot -> rank(Vec3.atBottomCenterOf(foot), foot));
		}
		lean(0);
	}

	private void rank(Vec3 at, @Nullable BlockPos foot) {
		Vec3 off = at.subtract(centre());
		double yaw = foot == null ? end.yaw() + 180 : Archers.quarter(level(), foot) * 90;
		Scene own = Scene.at(level(), at.add(0, 0.02, 0)).budget(SceneVfx.Kind.ESSENTIAL, 3).javaOnly();
		ClayMan man = new ClayMan(own, Vec3.ZERO, 1, yaw);
		own.start();
		ranks.add(new Leaner(at, foot, Math.signum(off.dot(across)), off.dot(along), own, man, yaw));
	}

	private List<BlockPos> heads() {
		return ranks.stream().filter(each -> each.foot != null).map(each -> each.foot.above(Archers.HEAD_LAYER)).toList();
	}

	/** Whoever is near sees the leaning figures only, and not the blocks behind them. */
	private void hideRanks() {
		Heads heads = Heads.of(level());
		if (heads != null && ticks < 8) {
			heads.take(heads());
		}
		tellRanks(true);
	}

	private void tellRanks(boolean hidden) {
		for (ServerPlayer player : level().players()) {
			if (Viewers.bedrock(player) || player.distanceToSqr(centre()) > 110 * 110) {
				continue;
			}
			for (Leaner each : ranks) {
				if (each.foot != null) {
					for (int layer = 1; layer <= 3; layer += 2) {
						BlockPos part = each.foot.above(layer);
						player.connection.send(hidden ? new ClientboundBlockUpdatePacket(part, Blocks.BARRIER.defaultBlockState()) : new ClientboundBlockUpdatePacket(level(), part));
					}
				}
			}
		}
	}

	/** They straighten up, and a moment later they are blocks again. */
	private void standDown() {
		lean = 0;
		ranks.forEach(each -> each.man.pose(yaw(each), 0, 0, each.look, 0, 12));
		Scene own = scene;
		Tasks.later(14, () -> {
			tellRanks(false);
			Heads heads = Heads.of(level());
			if (heads != null) {
				heads.giveBack(heads());
			}
		});
		Tasks.later(18, () -> {
			ranks.forEach(each -> each.scene.stop());
			if (own != null) {
				own.stop();
			}
			end.body(level(), true);
		});
	}

	private double yaw(Leaner each) {
		return each.foot == null ? end.yaw() + 180 : Archers.quarter(level(), each.foot) * 90;
	}

	private void lean(int step) {
		lean = step;
		ranks.forEach(each -> pose(each, LEAN[step], step == 0 ? 0 : 24));
		if (step > 0) {
			Acts.sound(level(), centre(), "block.grindstone.use", 4, 0.5);
			Acts.sound(level(), centre(), "block.chiseled_bookshelf.insert", 4, 0.5);
			ranks.forEach(each -> level().sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Archers.clay(1)), each.at.x, each.at.y + 0.6, each.at.z, 12, 0.8, 0.3, 0.8, 0.1));
		}
	}

	/** Leans one of them over the floor by so many degrees. */
	private void pose(Leaner each, double degrees, int ticks) {
		Vec3 to = across.scale(-each.side * degrees);
		each.man.pose(yaw(each), to.x, to.z, each.look, 0, ticks);
	}

	@Override
	protected void tickBody() {
		ticks++;
		// Nothing pushes it and nothing pulls it.
		if (ticks % 20 == 0 && boss().position().distanceToSqr(end.foot) > 0.01) {
			boss().teleportTo(end.foot.x, end.foot.y, end.foot.z);
		}
		if (ticks % 10 == 0) {
			watch();
		}
		if (ticks % 40 == 0) {
			tellRanks(true);
		}
		if (ticks % 20 == 0 && lean > 0) {
			squeeze();
		}
		if (ticks % 8 == 0 && lean > 0) {
			edges();
		}
	}

	/** Every head follows whoever is nearest, and in the second half so does its own. */
	private void watch() {
		long now = level().getGameTime();
		for (Leaner each : ranks) {
			ServerPlayer nearest = nearest(each.at);
			if (nearest != null && now >= each.downUntil) {
				double to = Archers.degrees(each.at.x, each.at.z, nearest.getX(), nearest.getZ());
				if (Math.abs(Mth.wrapDegrees(to - each.look)) > 7) {
					each.look += Math.clamp(Mth.wrapDegrees(to - each.look), -60, 60);
					pose(each, LEAN[lean], 9);
				}
			}
		}
		ServerPlayer nearest = nearest(end.foot);
		if (lookedRound && keeper != null && nearest != null) {
			Vec3 eyes = end.head();
			double to = Archers.degrees(eyes.x, eyes.z, nearest.getX(), nearest.getZ()), turn = Math.clamp(Mth.wrapDegrees(to - look), -18, 18);
			look += turn;
			double down = Math.toDegrees(Math.atan2(nearest.getEyeY() - eyes.y, Math.max(4, Math.hypot(nearest.getX() - eyes.x, nearest.getZ() - eyes.z))));
			keeper.pose(end.yaw(), 0, 0, look, Math.clamp(down, -26, 10), 9);
			if (Math.abs(turn) > 12) {
				Acts.sound(level(), eyes, "block.grindstone.use", 2, 0.5);
			}
		}
	}

	private @Nullable ServerPlayer nearest(Vec3 to) {
		ServerPlayer best = null;
		for (ServerPlayer player : level().players()) {
			if (!player.isSpectator() && player.isAlive() && (best == null || player.distanceToSqr(to) < best.distanceToSqr(to))) {
				best = player;
			}
		}
		return best;
	}

	/** Whoever is under the leaning ranks is pressed by them and pushed out towards the middle. */
	private void squeeze() {
		for (ServerPlayer player : present()) {
			Vec3 off = player.position().subtract(centre());
			double aside = off.dot(across), down = off.dot(along);
			if (Math.abs(aside) > ROOM[lean] + 0.3 && down > -20 && down < 27 && off.y < 14) {
				Damage.deal(player, boss(), Hit.mob(damage(pct(5))).knockback(0));
				Vec3 push = across.scale(-Math.signum(aside) * 0.55);
				player.setDeltaMovement(push.x, Math.max(player.getDeltaMovement().y, 0.1), push.z);
				player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
				Acts.sound(player, "block.decorated_pot.hit", 1, 0.6);
			}
		}
	}

	/** A line of clay dust on the floor along each side shows how far in the ranks come. */
	private void edges() {
		for (int side = -1; side <= 1; side += 2) {
			Vec3 from = centre().add(across.scale(side * ROOM[lean])).add(along.scale(-12)).add(0, 0.12, 0);
			Sfx.line(level(), from, from.add(along.scale(36)), new DustParticleOptions(CLAY, 1.1f), 1.5);
		}
	}

	@Override
	protected double damageTakenScale() {
		return level().getGameTime() < letGo ? 1.6 : 0.7;
	}

	// what it does

	/** A spot on the floor: so far from the middle towards the open end, and so far across. */
	private Vec3 floor(double down, double aside) {
		return centre().add(along.scale(down)).add(across.scale(aside));
	}

	private Vec3 flat(Vec3 at) {
		return new Vec3(at.x, centre().y, at.z);
	}

	/** Three arrows cross where somebody stands: one from the keeper and one from a figure on each side. None of them has a bow. */
	private Move noBow() {
		return Move.of("No Bow", (fight, target, windup) -> {
			Vec3 at = flat(target.position());
			List<Vec3> archers = new ArrayList<>();
			archers.add(flat(end.foot).add(along.scale(8)));
			for (int side = -1; side <= 1; side += 2) {
				int wanted = side;
				List<Leaner> row = ranks.stream().filter(each -> each.side == wanted).toList();
				if (!row.isEmpty()) {
					archers.add(flat(row.get(boss().getRandom().nextInt(row.size())).at));
				}
			}
			for (Vec3 from : archers) {
				Vec3 way = at.subtract(from), to = at.add(way.lengthSqr() < 1 ? along.scale(6) : way.normalize().scale(9));
				Telegraph mark = Telegraph.line(level(), from, to, 2.2, (int) windup, PAPER);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(11), 0.5, from);
					Sfx.line(level(), from.add(0, 1.6, 0), to.add(0, 0.8, 0), ParticleTypes.CRIT, 0.6);
				});
			}
			Acts.sound(level(), at, "item.crossbow.loading_middle", 2, 0.6);
			fight.after((int) windup, () -> Acts.sound(level(), at, "entity.arrow.shoot", 3, 0.6));
		});
	}

	/** Three squares of felt slide out from under the ranks on one side and go under the ranks on the other, with whoever is on them. */
	private Move feltSlide() {
		return Move.of("Felt Slide", (fight, target, windup) -> {
			int side = boss().getRandom().nextBoolean() ? 1 : -1, first = boss().getRandom().nextInt(3);
			double near = target.position().subtract(centre()).dot(along);
			for (int i = 0; i < 3; i++) {
				double down = i == 0 ? Math.clamp(near, -9, 24) : -9 + (first + i * 2) % 6 * 6.6;
				Vec3 from = floor(down, side * RANKS), to = floor(down, -side * RANKS);
				Telegraph mark = Telegraph.line(level(), from, to, 4.6, (int) windup, FELT);
				fight.mark(mark, () -> {
					for (ServerPlayer player : fight.hit(mark, pct(9), 0, from)) {
						Vec3 way = across.scale(-side * 1.5);
						player.setDeltaMovement(way.x, 0.25, way.z);
						player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
					}
					felt(from, to);
				});
			}
			Acts.sound(level(), centre(), "block.wool.break", 3, 0.5);
		});
	}

	private void felt(Vec3 from, Vec3 to) {
		Scene slide = Scene.at(level(), from).budget(SceneVfx.Kind.COSMETIC, 1);
		var cloth = slide.add(Displays.block(Blk.of("green_wool"), Xf.at(0, 0.06, 0).scale(5, 0.12f, 5).pivot(0.5f, 0.5f, 0.5f)));
		Vec3 way = to.subtract(from);
		slide.at(1, () -> slide.tween(cloth, Xf.at(way.x, 0.06, way.z).scale(5, 0.12f, 5).pivot(0.5f, 0.5f, 0.5f), 12)).lifetime(15).start();
		Acts.sound(level(), from.add(way.scale(0.5)), "block.wool.step", 3, 0.5);
	}

	/** Everything on the shelf is pushed up together, one half of the floor and then the other. Afterwards it has let go for a moment. */
	private Move shelf() {
		return Move.of("Close Up", (fight, target, windup) -> {
			boolean nearFirst = target.position().subtract(centre()).dot(along) < 6;
			double[][] halves = nearFirst ? new double[][] {{-13, 6}, {6, 26}} : new double[][] {{6, 26}, {-13, 6}};
			for (int i = 0; i < 2; i++) {
				Vec3 from = floor(halves[i][0], 0), to = floor(halves[i][1], 0);
				Telegraph mark = Telegraph.line(level(), from, to, 2 * RANKS - 2, (int) windup + i * 26, CLAY);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(16), 0.8, flat(end.foot));
					ranks.stream().filter(each -> flat(each.at).distanceTo(from.add(to).scale(0.5)) < 17).forEach(this::nudge);
					Acts.sound(level(), from, "block.chiseled_bookshelf.insert", 4, 0.5);
					Acts.sound(level(), from, "block.decorated_pot.shatter", 2, 0.6);
				});
			}
			letGo = level().getGameTime() + (long) windup + 26 + 20 * 5;
		});
	}

	/** One of them rocks inwards and back. */
	private void nudge(Leaner each) {
		pose(each, Math.min(80, LEAN[lean] + 16), 4);
		Tasks.later(6, () -> {
			if (each.scene.isEnded()) {
				return;
			}
			pose(each, LEAN[lean], 8);
		});
	}

	/** Flakes of paint as big as doors come down, one on everybody and a few more round them, in the four colours it is painted in. */
	private Move loosePaint() {
		return Move.of("Loose Paint", (fight, target, windup) -> {
			List<Vec3> spots = new ArrayList<>(everyone());
			spots.addAll(round(target.position(), 4, 5.5, boss().getRandom().nextDouble() * 6));
			for (int i = 0; i < spots.size(); i++) {
				Vec3 at = flat(spots.get(i));
				int colour = PAINTS[i % 4];
				Telegraph mark = Telegraph.circle(level(), at, 2.9, (int) windup + i % 3 * 5, colour);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(11), 0.4, at);
					Sfx.circle(level(), at.add(0, 0.2, 0), 2.6, new DustParticleOptions(colour, 2f), 26);
					level().sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Archers.clay(i4(colour))), at.x, at.y + 0.4, at.z, 24, 1.2, 0.2, 1.2, 0.2);
					Acts.sound(level(), at, "block.decorated_pot.shatter", 1.4, 0.9);
				});
			}
			Acts.sound(level(), end.head(), "block.suspicious_gravel.break", 3, 0.6);
		});
	}

	/** Which layer of a figure is painted a colour, for the dust. */
	private static int i4(int colour) {
		return colour == PAINTS[0] ? 4 : colour == PAINTS[1] ? 1 : colour == PAINTS[2] ? 0 : 2;
	}

	/** One side goes over one after another, from the keeper outwards, each right across the middle. The other side of the floor is safe. */
	private Move dominoes() {
		return Move.of("Dominoes", (fight, target, windup) -> {
			double aside = target.position().subtract(centre()).dot(across);
			double side = aside >= 0 ? 1 : -1;
			List<Leaner> row = ranks.stream().filter(each -> each.side == side).sorted(java.util.Comparator.comparingDouble(each -> each.from)).toList();
			for (int i = 0; i < row.size(); i++) {
				Leaner each = row.get(i);
				Vec3 from = flat(each.at), to = floor(each.from, -side * 0.6);
				Telegraph mark = Telegraph.line(level(), from, to, 7.6, (int) windup + i * 7, CLAY);
				fight.mark(mark, () -> {
					each.downUntil = level().getGameTime() + 34;
					pose(each, 84, 5);
					fight.hit(mark, pct(17), 0.9, from);
					Acts.sound(level(), to, "block.decorated_pot.shatter", 2, 0.5);
					Tasks.later(22, () -> {
						if (!each.scene.isEnded()) {
							pose(each, LEAN[lean], 12);
						}
					});
				});
			}
			Acts.sound(level(), centre(), "block.grindstone.use", 3, 0.6);
		});
	}

	/** It has turned its head, and it looks straight down the middle of the floor. */
	private Move stare() {
		return Move.of("Straight Look", (fight, target, windup) -> {
			Vec3 from = floor(-13, 0), to = floor(27, 0);
			Telegraph mark = Telegraph.line(level(), from, to, 4.4, (int) windup, 0xFFF2C8);
			fight.mark(mark, () -> {
				fight.hit(mark, pct(18), 0.6, from);
				com.civilcraft.vfx.Beam.fire(level(), end.head().add(along.scale(4)), to.add(0, 0.4, 0), new com.civilcraft.vfx.Beam.Options(0xFFE9A8, 1.2f, 10, true));
				Acts.sound(level(), centre(), "block.beacon.deactivate", 4, 0.6);
			});
			Acts.sound(level(), end.head(), "block.grindstone.use", 4, 0.5);
		});
	}

	/** Whether a floor has room for it, which a test asks. */
	static double room(int step) {
		return ROOM[step];
	}

	/** What a full hit of its own takes from somebody, for the arrows of the figures that stand up. */
	static Hit arrow(ServerPlayer player, double share) {
		return Hit.mob(Vitals.maxHp(player) * share).knockback(0.5);
	}
}
