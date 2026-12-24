package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Gates;
import com.civilcraft.world.copies.Masonry;
import com.civilcraft.world.copies.piece.Bobs;
import com.civilcraft.world.copies.piece.Pyramid;
import com.civilcraft.world.copies.piece.PyramidInside;
import com.civilcraft.world.copies.piece.PyramidLand;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.TrailParticleOption;
import net.minecraft.network.protocol.game.ClientboundAddEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Where down is in F11. A line hangs from the top of the sky with a bob on it as big as a house, and it swings: out to the south east of
 * the pyramid and over to the north west in eighty seconds, a little off the middle, on a plane that itself wanders to and fro in half an
 * hour. Down is where the bob is. The further out it swings the more everything runs that way: loose sand, whatever lies about, the river up one bank
 * and anybody who is not holding on. Crouching holds. Nobody is ever pushed off an edge.
 *
 * <p>All of it is worked out from the time, so everybody in the copy sees the same swing. The bob comes to rest while somebody holds the
 * level in the chamber and for a while after the keeper is beaten, and in the keeper's fight it goes where the keeper goes.
 */
public final class PlumbLine {
	/** How long the line is, how far out the bob swings and how far it passes from the middle. */
	public static final double LONG = 600, REACH = 300, ASIDE = 30;
	/** How far over the field the point of the bob is at its lowest. */
	public static final double LOW = 9;
	/** Ticks for once there and back, and for the plane of the swing to wander out and come home. */
	public static final int PERIOD = 1600, ROUND = 40000;
	/** Which way the plane of the swing lies, counted from east to south, and how far it wanders. The river runs east, so it always gets some. */
	private static final double PLANE = 0.72, WANDER = 0.38;
	/** Less of a lean than this moves nobody. */
	static final double HOLDS = 0.28;
	/** What a push is at the most, for two ticks of standing on the ground. */
	private static final double PUSH = 0.045;
	/** Nobody is pushed this near a doorway, and only at twice this is it the full push again. */
	private static final double CALM = 16;
	/** How far down a drop is that nobody is pushed over, and how far ahead it is looked for. */
	private static final int DEEP = 3;
	private static final double AHEAD = 2.6;
	/** How near the level somebody stays who holds it. */
	private static final double ARM = 4.5;
	/** The real floor of the water in the river is this far under the desert. */
	private static final int RIVER = PyramidLand.BASE - PyramidLand.DEEP;

	private static final Map<ServerLevel, PlumbLine> OF = new HashMap<>();

	private final ServerLevel level;
	private PyramidLand land;
	private final Map<UUID, PlumbSight> sights = new HashMap<>();
	private final Map<UUID, Set<BlockPos>> risen = new HashMap<>();
	private final Set<UUID> told = new HashSet<>();
	/** How much of its swing the bob does: 1 for all of it and 0 at rest. */
	private double swings = 1;
	private double before;
	private long awakeUntil, restUntil;
	private @Nullable UUID holder;
	private @Nullable Vec3 fight, fightLean;
	private long fightUntil;

	private PlumbLine(ServerLevel level) {
		this.level = level;
	}

	// sums

	/** Where the point of the bob is at a time, from the middle of the field: east, up from its lowest and south. */
	public static Vec3 swing(double time, double share) {
		double t = time / PERIOD * Math.PI * 2, turn = PLANE + WANDER * Math.sin(time / ROUND * Math.PI * 2), far = REACH * Math.sin(t) * share, aside = ASIDE * Math.cos(t) * share;
		double x = far * Math.cos(turn) - aside * Math.sin(turn), z = far * Math.sin(turn) + aside * Math.cos(turn);
		return new Vec3(x, LONG - Math.sqrt(LONG * LONG - x * x - z * z), z);
	}

	/** Which way everything leans at a time and how much, 1 the most there is. */
	public static Vec3 lean(double time, double share) {
		Vec3 at = swing(time, share);
		return new Vec3(at.x / REACH, 0, at.z / REACH);
	}

	/** How hard somebody is pushed by a lean, from 0 to 1. */
	static double pushed(double lean) {
		return Math.clamp((lean - HOLDS) / (1 - HOLDS), 0, 1);
	}

	// whose it is

	static void hook() {
		Bobs.follow(PlumbLine::everywhere);
		PyramidInside.paint(Courses::words);
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			for (PlumbLine line : List.copyOf(OF.values())) {
				if (line.level.getGameTime() > line.awakeUntil) {
					OF.remove(line.level);
					line.sights.values().forEach(PlumbSight::close);
					Courses.forget(line.level);
				} else {
					line.tick();
				}
			}
		});
		UseBlockCallback.EVENT.register((player, world, hand, hit) -> {
			if (hand != InteractionHand.MAIN_HAND || !(world instanceof ServerLevel in) || !(player instanceof ServerPlayer who) || of(in) == null || who.isSpectator()) {
				return InteractionResult.PASS;
			}
			if (Masonry.isLevel(in.getBlockState(hit.getBlockPos()))) {
				of(in).hold(who);
				return InteractionResult.SUCCESS;
			}
			Courses courses = Courses.of(in);
			return courses != null && courses.click(who, hit.getBlockPos()) ? InteractionResult.SUCCESS : InteractionResult.PASS;
		});
	}

	/** Keeps the line of a world swinging a while longer. Called once a second for each person in it. */
	static PlumbLine wake(ServerLevel level, PyramidLand land) {
		PlumbLine line = OF.computeIfAbsent(level, PlumbLine::new);
		line.land = land;
		line.awakeUntil = level.getGameTime() + 45;
		return line;
	}

	public static @Nullable PlumbLine of(ServerLevel level) {
		return OF.get(level);
	}

	/** Which way things lean at a place right now, and nothing where no line hangs. */
	public static Vec3 at(ServerLevel level, Vec3 place) {
		PlumbLine line = OF.get(level);
		return line == null ? Vec3.ZERO : line.leanAt(place);
	}

	/** Which way everything leans in a world, for what hangs from its posts. */
	public static Vec3 everywhere(ServerLevel level) {
		PlumbLine line = OF.get(level);
		return line == null ? Vec3.ZERO : lean(level.getGameTime(), line.swings);
	}

	private Vec3 leanAt(Vec3 place) {
		return fight != null && fightLean != null && place.distanceToSqr(fight) < 60 * 60 ? fightLean : lean(level.getGameTime(), swings);
	}

	/** The middle of the field, a block over it. */
	private Vec3 middle() {
		return new Vec3(land.x, PyramidLand.BASE + Pyramid.TOP + 1, land.z);
	}

	/** Where the point of the bob is in the world. */
	public Vec3 bob() {
		return middle().add(swing(level.getGameTime(), swings)).add(0, LOW, 0);
	}

	/** The keeper has the bob: round its fight things lean the way it says, and nobody sees another one in the sky. */
	void lend(Vec3 centre, Vec3 lean) {
		fight = centre;
		fightLean = lean;
		fightUntil = level.getGameTime() + 30;
	}

	/** Down stays put for a while. */
	void rest(int ticks) {
		restUntil = level.getGameTime() + ticks;
	}

	boolean resting() {
		return level.getGameTime() < restUntil;
	}

	private void hold(ServerPlayer player) {
		holder = player.getUUID();
		Txt.actionBar(player, "&6You hold the bob still with one finger. &7So does the other one.");
		Acts.sound(level, player.position(), "block.copper_bulb.turn_off", 1, 0.6);
	}

	// every tick

	private void tick() {
		long now = level.getGameTime();
		if (fight != null && now > fightUntil) {
			fight = null;
			fightLean = null;
		}
		boolean held = held();
		swings += Math.clamp((held || resting() || fight != null ? 0 : 1) - swings, -0.008, 0.006);
		Vec3 lean = lean(now, swings);
		double much = lean.length();
		List<ServerPlayer> people = level.players();
		if (now % 2 == 0) {
			for (ServerPlayer player : people) {
				drift(player, leanAt(player.position()), now);
			}
		}
		if (now % 4 == 0 && much > HOLDS) {
			slide(people);
		}
		if (now % 10 == 0) {
			for (ServerPlayer player : people) {
				sand(player, leanAt(player.position()));
			}
		}
		if (much > 0.5 && before <= 0.5) {
			for (ServerPlayer player : people) {
				creak(player, lean);
			}
		}
		if (now % 10 == 5) {
			for (ServerPlayer player : people) {
				river(player, lean);
			}
		}
		before = much;
		Courses courses = Courses.of(level);
		if (courses != null) {
			courses.tick(now);
		}
		Vec3 bob = bob();
		sights.values().removeIf(sight -> {
			boolean gone = sight.viewer.level() != level || sight.viewer.hasDisconnected() || !people.contains(sight.viewer);
			if (gone) {
				sight.close();
				risen.remove(sight.viewer.getUUID());
				told.remove(sight.viewer.getUUID());
			}
			return gone;
		});
		for (ServerPlayer player : people) {
			sights.computeIfAbsent(player.getUUID(), id -> new PlumbSight(player, level, land)).tick(now, bob, fight == null);
		}
	}

	/** Whether somebody still has a finger on the level. */
	private boolean held() {
		if (holder == null) {
			return false;
		}
		BlockPos at = land.pieces().getFirst().zone("subject");
		if (level.getPlayerByUUID(holder) instanceof ServerPlayer player && player.isAlive() && at.closerToCenterThan(player.position(), ARM)) {
			return true;
		}
		if (level.getPlayerByUUID(holder) instanceof ServerPlayer player) {
			Txt.actionBar(player, "&7You let go of it. Down begins to move again.");
		}
		holder = null;
		return false;
	}

	// what leans

	/** How much of a push is left near a doorway, which holds its own ground: nothing beside it and all of it a good way off. */
	private double loose(Vec3 place) {
		return Math.clamp((Gates.nearest(level, place) - CALM) / CALM, 0, 1);
	}

	private void drift(ServerPlayer player, Vec3 lean, long now) {
		double much = lean.length(), push = pushed(much) * loose(player.position());
		if (push <= 0 || player.isSpectator() || player.getAbilities().flying || player.isPassenger() || player.isShiftKeyDown() || player.isFallFlying() || player.onClimbable() || player.isSleeping()
			|| Gear.setForm(player, GreatPyramid.ARMOUR) > 0 || GreatPyramid.falls(player)) {
			return;
		}
		Vec3 way = lean.scale(1 / much);
		if (edge(player, way)) {
			return;
		}
		if (told.add(player.getUUID())) {
			Txt.actionBar(player, "&6Down has moved. &7It is where the bob is now. &fCrouch &7to hold your ground.");
		}
		double speed = PUSH * push * (player.onGround() ? 1 : player.isInWater() ? 0.4 : 0.16);
		if (!Viewers.bedrock(player)) {
			player.connection.send(new ClientboundAddEntityMotionPacket(player.getId(), way.scale(speed)));
		} else if (now % 4 == 0) {
			// That game only knows a speed and not a push, so it is told the one it had and a little more.
			player.connection.send(new ClientboundSetEntityMotionPacket(player.getId(), player.getKnownMovement().multiply(1, 0, 1).add(way.scale(speed * 2)).add(0, player.onGround() ? 0 : player.getKnownMovement().y, 0)));
		}
	}

	/** Whether there is a drop within a few steps that way. */
	private boolean edge(Entity who, Vec3 way) {
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		int feet = (int) Math.floor(who.getY() + 0.01);
		for (double far = 0.5; far <= AHEAD; far += 0.7) {
			int x = (int) Math.floor(who.getX() + way.x * far), z = (int) Math.floor(who.getZ() + way.z * far);
			if (solid(at.set(x, feet, z)) || solid(at.set(x, feet + 1, z))) {
				return false;
			}
			boolean floor = false;
			for (int down = 1; down <= DEEP + 1 && !floor; down++) {
				floor = solid(at.set(x, feet - down, z)) || level.getBlockState(at).getBlock() instanceof LiquidBlock;
			}
			if (!floor) {
				return true;
			}
		}
		return false;
	}

	private boolean solid(BlockPos at) {
		return !level.getBlockState(at).getCollisionShape(level, at).isEmpty();
	}

	/** What lies about near people and whatever walks there goes the same way. The keeper does not. */
	private void slide(List<ServerPlayer> people) {
		Set<Entity> moved = new HashSet<>();
		for (ServerPlayer player : people) {
			Vec3 lean = leanAt(player.position());
			double push = pushed(lean.length()) * loose(player.position());
			if (push <= 0) {
				continue;
			}
			Vec3 way = lean.normalize();
			for (Entity each : level.getEntitiesOfClass(Entity.class, player.getBoundingBox().inflate(24), other -> other instanceof ItemEntity || other instanceof Mob)) {
				if (!each.onGround() || each.isPassenger() || !moved.add(each) || each instanceof Mob mob && (mob.isNoAi() || BossFight.of(mob) != null)) {
					continue;
				}
				if (!edge(each, way)) {
					each.setDeltaMovement(each.getDeltaMovement().add(way.scale(push * (each instanceof ItemEntity ? 0.11 : 0.07))));
				}
			}
		}
	}

	/** Sand that runs along the ground, and down from every ceiling. */
	private void sand(ServerPlayer player, Vec3 lean) {
		double much = lean.length();
		if (much < HOLDS) {
			return;
		}
		boolean plain = Viewers.bedrock(player);
		var random = level.getRandom();
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		for (int i = 0; i < 3 + 9 * much; i++) {
			int x = player.getBlockX() + random.nextInt(27) - 13, z = player.getBlockZ() + random.nextInt(27) - 13, y = ground(at, x, player.getBlockY() + 3, z);
			if (y == Integer.MIN_VALUE) {
				continue;
			}
			double px = x + random.nextDouble(), pz = z + random.nextDouble(), run = (2 + 3.5 * random.nextDouble()) * much;
			int tx = (int) Math.floor(px + lean.x / much * run), tz = (int) Math.floor(pz + lean.z / much * run), ty = ground(at, tx, y + 2, tz);
			int colour = colour(level.getBlockState(at.set(x, y - 1, z)));
			if (plain || ty == Integer.MIN_VALUE || Math.abs(ty - y) > 1) {
				level.sendParticles(player, Viewers.dust(colour, 0.9f), false, false, px, y + 0.08, pz, 1, 0.1, 0.02, 0.1, 0);
			} else {
				level.sendParticles(player, new TrailParticleOption(new Vec3(px + lean.x / much * run, ty + 0.06, pz + lean.z / much * run), colour, 12 + random.nextInt(14)), false, false, px, y + 0.06, pz, 1, 0.05, 0, 0.05, 0);
			}
		}
		if (much > 0.6) {
			int x = player.getBlockX() + random.nextInt(9) - 4, z = player.getBlockZ() + random.nextInt(9) - 4;
			for (int y = player.getBlockY() + 2; y < player.getBlockY() + 14; y++) {
				if (solid(at.set(x, y, z))) {
					level.sendParticles(player, new BlockParticleOption(ParticleTypes.FALLING_DUST, Blk.of("cc:pyramid_sand")), false, false, x + 0.5, y - 0.1, z + 0.5, 3, 0.3, 0, 0.3, 0);
					break;
				}
			}
		}
	}

	private static int colour(BlockState under) {
		return under.is(Blocks.PACKED_MUD) || under.is(Blocks.MUD_BRICKS) || under.is(Blk.of("cc:pyramid_brick").getBlock()) ? 0xC0996A : 0xF3EBD8;
	}

	/** The first free block over the ground at a column, looking down from a height, or the least number there is. */
	private int ground(BlockPos.MutableBlockPos at, int x, int from, int z) {
		if (!level.hasChunk(x >> 4, z >> 4) || solid(at.set(x, from, z))) {
			return Integer.MIN_VALUE;
		}
		for (int y = from - 1; y > from - 10; y--) {
			if (solid(at.set(x, y, z))) {
				return y + 1;
			}
		}
		return Integer.MIN_VALUE;
	}

	/** Timber, stone and rope take the weight on their other side. */
	private void creak(ServerPlayer player, Vec3 lean) {
		Vec3 from = player.position().subtract(lean.normalize().scale(7)).add(0, 3, 0);
		boolean brick = level.getBlockState(player.getOnPos()).is(Blocks.PACKED_MUD) || level.getBlockState(player.getOnPos()).is(Blk.of("cc:pyramid_brick").getBlock());
		Acts.sound(level, from, brick ? "entity.creaking.sway" : "block.grindstone.use", brick ? 1.1 : 0.5, brick ? 0.6 : 0.5);
		Acts.sound(level, from, "block.sand.break", 0.7, 0.5);
	}

	// the river

	/** Water climbs the bank it leans to. Nobody but the people near it is shown any of that, and no water is ever moved. */
	private void river(ServerPlayer player, Vec3 lean) {
		Set<BlockPos> shown = risen.computeIfAbsent(player.getUUID(), id -> new HashSet<>());
		double dz = player.getZ() - land.z - PyramidLand.RIVER;
		int high = Math.abs(dz) > 110 || Math.abs(lean.z) < 0.26 ? 0 : Math.abs(lean.z) < 0.5 ? 1 : 2;
		if (high == 0 && shown.isEmpty()) {
			return;
		}
		Map<BlockPos, BlockState> want = new HashMap<>();
		if (high > 0) {
			int side = lean.z > 0 ? 1 : -1;
			for (int x = player.getBlockX() - 26; x <= player.getBlockX() + 26; x++) {
				double middle = middle(x);
				for (int off = PyramidLand.WATER - 7; off <= PyramidLand.WATER + 6; off++) {
					int z = (int) Math.round(middle + side * off);
					for (int up = 1; up <= high; up++) {
						// It lies deepest against the bank and thins out to the middle of the river.
						int thin = PyramidLand.WATER + 1 - off + (up - 1) * 4;
						BlockPos at = new BlockPos(x, RIVER + up, z);
						if (thin < 8 && level.isLoaded(at) && level.getBlockState(at).isAir()) {
							want.put(at, Blocks.WATER.defaultBlockState().setValue(LiquidBlock.LEVEL, Math.clamp(thin, 0, 7)));
						}
					}
				}
			}
		}
		List<BlockPos> gone = new ArrayList<>(shown);
		gone.removeIf(want::containsKey);
		for (BlockPos at : gone) {
			player.connection.send(new ClientboundBlockUpdatePacket(at, level.getBlockState(at)));
			shown.remove(at);
		}
		int left = 220;
		for (Map.Entry<BlockPos, BlockState> each : want.entrySet()) {
			if (!shown.contains(each.getKey()) && left-- > 0) {
				player.connection.send(new ClientboundBlockUpdatePacket(each.getKey(), each.getValue()));
				shown.add(each.getKey());
			}
		}
	}

	/** Where the middle of the river is at a column, from north to south. */
	private double middle(int x) {
		double south = land.z + PyramidLand.RIVER + 200;
		return south - land.river(x, south);
	}
}
