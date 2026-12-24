package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Ids;
import com.civilcraft.core.text.Txt;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Rigging;
import com.civilcraft.world.copies.piece.FlightLand;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.TrailParticleOption;
import net.minecraft.network.protocol.game.ClientboundAddEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundUpdateAttributesPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The one gust of F12. It came in off the sea with the feather and it is still the same one: always from the south, never stronger or
 * weaker for long, and nothing that leaves the ground falls properly in it. {@link Gust} has the sums. This is where they meet people:
 * who is in the lee of what, what somebody's keys say, the bar on the machine that people hold on to, and everything else that is
 * loose, whether it is dropped, shot, dug out or alive.
 *
 * <p>Every half minute the gust swells and the machine heaves. Whoever has hold of the bar on its wing then is thrown the way they look,
 * about as far as the machine would have come.
 */
public final class OneGust {
	/** Ticks from one heave of the machine to the next, and how long the gust takes to swell. */
	public static final int HEAVE = 600, SWELLS = 120;
	/** How near the bar somebody has to stay who has hold of it. */
	private static final double ARM = 3.4;
	/** What a step against or with the wind loses or gains, for two ticks of walking. */
	private static final double WALK = 0.02;
	/** What the wind sock does to whoever stands in it. */
	private static final double SOCK = 0.075;
	/** What a key does for somebody in the air every tick. */
	private static final double STEER = 0.0196;
	/** How heavy somebody is who has just been blown off their feet. */
	private static final double TOSSED = Gust.SINKING * 3;
	/** How much faster somebody on the other game walks with the wind, and slower against it. */
	private static final double PACE = 0.11;
	/** Whoever is this far from where they were two ticks ago has not been carried there. */
	private static final double AWAY = 28;
	/** How long somebody on the other game falls slowly each time they are told to. */
	private static final int SLOWLY = 20;
	private static final Identifier WEIGHT = Ids.of("flight_weight"), SLIP = Ids.of("flight_slip"), STEP = Ids.of("flight_step"), FALLS = Ids.of("flight_falls"), WALKS = Ids.of("flight_walks");
	private static final int SAND = 0xCFCABD, PALE = 0xEDE9DE;

	private static final Vec3 NORTH = new Vec3(0, 0, -1);

	private static final Map<ServerLevel, OneGust> OF = new HashMap<>();

	private final ServerLevel level;
	private FlightLand land;
	private final Map<UUID, Rider> riders = new HashMap<>();
	private long awakeUntil, stillUntil;
	private @Nullable Vec3 lentAt;
	private Vec3 lentWay = NORTH;
	private double lentWide, lentShare = 1;
	private long lentUntil;

	/** What is kept of somebody who is in it. */
	private static final class Rider {
		final Gust.Body body = new Gust.Body();
		/** Only for somebody on the other game. */
		final Gust.Flown flown = new Gust.Flown();
		private @Nullable BlockPos bar;
		private Vec3 at;
		/** How many looks in a row they have hung in the air without moving at all. Nobody does. Their line is stuck. */
		private int unheard;
		private double weight = Gust.PLAIN, drag = 1;
		private boolean moved, indoors, sings, hintedJump, hintedHold, hintedBar;

		Rider(ServerPlayer player) {
			at = player.position();
		}
	}

	private OneGust(ServerLevel level) {
		this.level = level;
	}

	// sums

	/** How much the gust has swollen at a time, 0 to 1. It lets go all at once. */
	public static double swell(long time) {
		double t = Math.floorMod(time, (long) HEAVE) - (HEAVE - SWELLS);
		return t <= 0 ? 0 : t / SWELLS * t / SWELLS;
	}

	/** Which way and how fast somebody is thrown who looks that way: over the elevator and never back into the wings. */
	static Vec3 thrown(float yaw, float pitch) {
		double off = Math.clamp(net.minecraft.util.Mth.wrapDegrees(yaw), -72, 72), up = Math.toRadians(Math.clamp(-pitch, 34, 58));
		// Whoever looks straight ahead goes straight ahead, to where the machine would come down.
		double turn = Math.toRadians(Math.abs(off) < 14 ? 0 : off), flat = Gust.THROW * Math.cos(up);
		return new Vec3(-Math.sin(turn) * flat, Gust.THROW * Math.sin(up), Math.cos(turn) * flat);
	}

	// whose it is

	static void hook() {
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			if (server.getTickCount() % 2 == 0) {
				server.getPlayerList().getPlayers().forEach(FirstFlight::glide);
			}
			for (OneGust gust : List.copyOf(OF.values())) {
				if (gust.level.getGameTime() > gust.awakeUntil) {
					gust.riders.forEach((id, rider) -> gust.leave(id));
					OF.remove(gust.level);
					FlightSight.close(gust.level);
				} else {
					gust.tick();
				}
			}
		});
		UseBlockCallback.EVENT.register((player, world, hand, hit) -> {
			if (hand != InteractionHand.MAIN_HAND || !(world instanceof ServerLevel in) || !(player instanceof ServerPlayer who) || who.isSpectator() || !Rigging.isGrip(in.getBlockState(hit.getBlockPos()))) {
				return InteractionResult.PASS;
			}
			OneGust gust = of(in);
			if (gust == null) {
				return InteractionResult.PASS;
			}
			gust.hold(who, hit.getBlockPos());
			return InteractionResult.SUCCESS;
		});
	}

	/** When a server has stopped its worlds are gone, and the wind in them with it. */
	static void forget() {
		OF.clear();
		FlightSight.forget();
	}

	/** Keeps the wind of a world blowing a while longer. Called once a second for each person in it. */
	static OneGust wake(ServerLevel level, FlightLand land) {
		OneGust gust = OF.computeIfAbsent(level, OneGust::new);
		gust.land = land;
		gust.awakeUntil = level.getGameTime() + 45;
		return gust;
	}

	public static @Nullable OneGust of(ServerLevel level) {
		return OF.get(level);
	}

	/** It drops for a while. Whatever is in the air sinks. */
	void still(int ticks) {
		stillUntil = Math.max(stillUntil, level.getGameTime() + ticks);
	}

	boolean isStill() {
		return level.getGameTime() < stillUntil;
	}

	/** The keeper has hold of the wind round its fight and gives this share of it, and it blows the way the keeper looks. */
	void lend(Vec3 centre, double wide, Vec3 way, double share) {
		lentAt = centre;
		lentWide = wide;
		lentWay = way;
		lentShare = share;
		lentUntil = level.getGameTime() + 25;
	}

	private boolean lent(Vec3 at) {
		return lentAt != null && level.getGameTime() < lentUntil && at.distanceToSqr(lentAt) < lentWide * lentWide;
	}

	/** Which way it blows at a place. There is only one, but for where the keeper is. */
	Vec3 way(Vec3 at) {
		return lent(at) ? lentWay : NORTH;
	}

	/** How much of the wind there is at a place, whatever stands in its way. */
	double blows(Vec3 at) {
		if (isStill()) {
			return 0;
		}
		return lent(at) ? lentShare : 1;
	}

	/** Whether somebody is off the ground here and the wind has them. */
	public static boolean flies(ServerPlayer player) {
		OneGust gust = of(player.level());
		Rider rider = gust == null ? null : gust.riders.get(player.getUUID());
		return rider != null && rider.body.way != Gust.Way.STANDS && !player.onGround();
	}

	// every tick

	private void tick() {
		long now = level.getGameTime();
		List<ServerPlayer> people = level.players();
		for (UUID id : List.copyOf(riders.keySet())) {
			if (people.stream().noneMatch(player -> player.getUUID().equals(id))) {
				leave(id);
				riders.remove(id);
			}
		}
		double swell = isStill() ? 0 : swell(now);
		for (ServerPlayer player : people) {
			Rider rider = riders.computeIfAbsent(player.getUUID(), id -> new Rider(player));
			if (now % 2 == 0) {
				carry(player, rider, swell, now);
			}
			if (now % 3 == 0) {
				sand(player, rider, now);
			}
			if (now % 20 == 7) {
				rider.indoors = indoors(player);
			}
			if (rider.bar != null) {
				holding(player, rider, swell, now);
			}
		}
		if (now % 4 == 1) {
			loose(people);
		}
		heave(now, people);
		FlightSight.tick(level, land, now, swell);
	}

	/** Whether the wind has anything to do with somebody just now. */
	private static boolean mayCarry(ServerPlayer player) {
		return !FirstFlight.twelve(player) && player.isAlive() && !player.isSpectator() && !player.getAbilities().flying && !player.isPassenger() && !player.isSleeping() && !player.isFallFlying() && !player.onClimbable() && !player.isInWater() && !player.isInLava();
	}

	private void carry(ServerPlayer player, Rider rider, double swell, long now) {
		player.resetFallDistance();
		rider.moved |= !player.position().equals(rider.at);
		boolean other = Viewers.bedrock(player);
		if (!mayCarry(player)) {
			weigh(player, rider, Gust.PLAIN, 1);
			if (other) {
				walks(player, 0);
				rider.flown.rests();
			}
			rider.body.way = Gust.Way.STANDS;
			rider.body.air = 0;
			quiet(player, rider);
			return;
		}
		steps(player);
		if (!rider.moved || !player.connection.hasClientLoaded()) {
			// Their game may still be drawing the land. It would keep every push and let them all go at once.
			weigh(player, rider, Gust.STANDING, 1);
			return;
		}
		player.connection.resetFlyingTicks();
		Vec3 at = player.position(), m = land.measure(at), is = player.getKnownMovement();
		// The machine throws people fast, and after a hitch a good piece of their way comes in at once.
		boolean away = rider.body.way != Gust.Way.THROWN && !rider.at.closerThan(at, AWAY);
		rider.unheard = !player.onGround() && at.equals(rider.at) ? rider.unheard + 1 : 0;
		rider.at = at;
		if (rider.unheard > 1 && !other) {
			// Every push would wait for them and they would get all of them at once.
			return;
		}
		if (away) {
			// What is known of how they move is still from where they were.
			rider.flown.rests();
			rider.body.way = Gust.Way.STANDS;
			rider.body.air = 0;
			return;
		}
		int c = (int) Math.floor(m.x), s = (int) Math.floor(m.z);
		Input keys = player.getLastClientInput();
		boolean ground = player.onGround(), crouch = keys.shift() && rider.bar == null, sock = FlightLand.sock(m);
		double share = blows(at) * (rider.indoors && !sock ? 0.08 : 1), late = 1 + player.connection.latency() / Math.max(50, level.getServer().getCurrentSmoothedTickTime());
		Round round = new Round(player, m, c, s, share);
		Vec3 goes = Vec3.ZERO;
		if (other) {
			goes = goes(player, keys);
		}
		Gust.Turn turn = other ? rider.flown.look(rider.body, ground, keys.jump(), crouch, m.y, is.x, is.y, is.z, goes.x * STEER, goes.z * STEER, late, round, swell)
			: Gust.look(rider.body, ground, keys.jump(), crouch, m.y, is.y, late, round, swell);
		if (ground && rider.body.way != Gust.Way.THROWN) {
			// Afoot it only makes a step longer or shorter.
			boolean walks = keys.forward() || keys.backward() || keys.left() || keys.right();
			double open = walks && !crouch ? round.open() : 0;
			weigh(player, rider, turn.weight(), 1);
			if (other) {
				walks(player, Math.round(4 * goes.dot(way(at)) * open) / 4.0 * PACE);
				// A word about speed that comes while they jump would take the jump away again.
				if (sock && !crouch && !keys.jump() && now % 4 == 0) {
					player.connection.send(new ClientboundSetEntityMotionPacket(player.getId(), new Vec3(is.x, 0, is.z).add(way(at).scale(4 * SOCK))));
				}
			} else if (sock && !crouch) {
				push(player, SOCK, 0);
			} else if (open > 0.3) {
				push(player, WALK * open, 0);
			}
			quiet(player, rider);
			return;
		}
		double up = turn.up() * FirstFlight.lift(player);
		if (other) {
			Vec3 push = way(at).scale(turn.along());
			tell(player, rider.flown.go(turn, push.x, up, push.z));
		} else {
			weigh(player, rider, turn.weight(), turn.drag());
			push(player, turn.along(), up);
		}
		sing(player, rider);
		hint(player, rider);
	}

	/** Which way somebody's keys take them, as long as one block when any of them is down. */
	private static Vec3 goes(ServerPlayer player, Input keys) {
		double ahead = (keys.forward() ? 1 : 0) - (keys.backward() ? 1 : 0), left = (keys.left() ? 1 : 0) - (keys.right() ? 1 : 0), yaw = Math.toRadians(player.getYRot());
		return new Vec3(left * Math.cos(yaw) - ahead * Math.sin(yaw), 0, ahead * Math.cos(yaw) + left * Math.sin(yaw)).normalize();
	}

	/** Tells somebody's game how heavy they are and how much the air holds them, and only when that is something new. */
	private void weigh(ServerPlayer player, Rider rider, double weight, double drag) {
		if (Math.abs(rider.weight - weight) < 1e-6 && Math.abs(rider.drag - drag) < 1e-6) {
			return;
		}
		rider.weight = weight;
		rider.drag = drag;
		if (Viewers.bedrock(player)) {
			return;
		}
		AttributeInstance heavy = change(player, Attributes.GRAVITY, WEIGHT, weight - Gust.PLAIN, AttributeModifier.Operation.ADD_VALUE), slips = change(player, Attributes.AIR_DRAG_MODIFIER, SLIP, drag - 1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
		if (heavy != null && slips != null) {
			player.connection.send(new ClientboundUpdateAttributesPacket(player.getId(), List.of(heavy, slips)));
		}
	}

	private static @Nullable AttributeInstance change(LivingEntity who, Holder<Attribute> what, Identifier id, double by, AttributeModifier.Operation how) {
		AttributeInstance is = who.getAttribute(what);
		if (is == null) {
			return null;
		}
		AttributeModifier old = is.getModifier(id);
		if (Math.abs(by) < 1e-9) {
			is.removeModifier(id);
		} else if (old == null || Math.abs(old.amount() - by) > 1e-9) {
			is.addOrUpdateTransientModifier(new AttributeModifier(id, by, how));
		}
		return is;
	}

	/** A block of sand is no more than a step here, and nobody is hurt by coming down. */
	private static void steps(LivingEntity who) {
		change(who, Attributes.STEP_HEIGHT, STEP, 0.5, AttributeModifier.Operation.ADD_VALUE);
		change(who, Attributes.FALL_DAMAGE_MULTIPLIER, FALLS, -1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
	}

	private void leave(UUID id) {
		ServerPlayer player = level.getServer().getPlayerList().getPlayer(id);
		Rider rider = riders.get(id);
		if (player == null || rider == null) {
			return;
		}
		weigh(player, rider, Gust.PLAIN, 1);
		walks(player, 0);
		change(player, Attributes.STEP_HEIGHT, STEP, 0, AttributeModifier.Operation.ADD_VALUE);
		change(player, Attributes.FALL_DAMAGE_MULTIPLIER, FALLS, 0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
		quiet(player, rider);
	}

	private void push(ServerPlayer player, double along, double up) {
		if (Math.abs(along) + Math.abs(up) > 1e-4) {
			player.connection.send(new ClientboundAddEntityMotionPacket(player.getId(), way(player.position()).scale(along).add(0, up, 0)));
		}
	}

	/** Tells somebody on the other game how fast to go. */
	private static void tell(ServerPlayer player, Gust.Flown.Told told) {
		MobEffectInstance slowly = player.getEffect(MobEffects.SLOW_FALLING);
		if (told.slowly()) {
			if (slowly == null || slowly.getDuration() < SLOWLY / 2) {
				player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, SLOWLY, 0, true, false, false));
			}
		} else if (slowly != null && slowly.isAmbient() && slowly.getDuration() <= SLOWLY) {
			player.removeEffect(MobEffects.SLOW_FALLING);
		}
		player.connection.send(new ClientboundSetEntityMotionPacket(player.getId(), new Vec3(told.x(), told.y(), told.z())));
	}

	/** Makes somebody on the other game walk faster or slower by this share. */
	private static void walks(ServerPlayer player, double by) {
		change(player, Attributes.MOVEMENT_SPEED, WALKS, by, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
	}

	/** What stands round somebody: real blocks where they are and the land everywhere else. */
	private final class Round implements Gust.Land {
		private final ServerPlayer player;
		private final Vec3 m;
		private final int c, s;
		private final double share;
		private double open = -1;

		Round(ServerPlayer player, Vec3 m, int c, int s, double share) {
			this.player = player;
			this.m = m;
			this.c = c;
			this.s = s;
			this.share = share;
		}

		@Override
		public double ground(double ahead) {
			if (ahead > 0) {
				return land.floor(c + (int) ahead, s, m.y + 1);
			}
			double under = under(player, 14);
			return under == under ? under - FlightLand.BASE - 1 : Math.min(land.floor(c, s, m.y), m.y);
		}

		@Override
		public double open() {
			if (open < 0) {
				open = share <= 0 ? 0 : share * lee(player.position(), c, s, m.y);
			}
			return open;
		}

		@Override
		public double wall() {
			if (share < 0.4 || lent(player.position())) {
				return 99;
			}
			if (m.y < -0.5 && land.ring(m.x, m.z)) {
				return 1;
			}
			for (int d = 1; d <= 29; d += d < 4 ? 1 : d < 13 ? 3 : 4) {
				if (land.stands(c + d, s, m.y + 0.7)) {
					return d;
				}
			}
			return 99;
		}

		@Override
		public boolean roof() {
			BlockPos head = BlockPos.containing(player.getX(), player.getY() + 2.2, player.getZ());
			return solid(head) || solid(head.above());
		}
	}

	/** How much of the wind comes past what stands up the wind of a place: nothing close behind a dune or a wall, and a little just over the top of one. */
	private double lee(Vec3 at, int c, int s, double h) {
		if (h < -4) {
			return land.ring(c, s) ? 1 : 0;
		}
		BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
		Vec3 way = way(at);
		boolean over = false;
		for (int d = 1; d <= 8; d++) {
			int x = (int) Math.floor(at.x - way.x * d), z = (int) Math.floor(at.z - way.z * d);
			if (solid(pos.set(x, (int) Math.floor(at.y + 1.1), z))) {
				return d < 6 ? 0.06 : 0.3;
			}
			over |= d < 6 && solid(pos.set(x, (int) Math.floor(at.y + 0.1), z));
		}
		if (over) {
			return 0.34;
		}
		if (way != NORTH) {
			return 1;
		}
		for (int d = 6; d <= 18; d += 3) {
			if (land.stands(c - d, s, h + 1.1)) {
				return d < 10 ? 0.1 : 0.34;
			}
		}
		return 1;
	}

	private boolean solid(BlockPos at) {
		return level.hasChunk(at.getX() >> 4, at.getZ() >> 4) && !level.getBlockState(at).getCollisionShape(level, at).isEmpty();
	}

	/** The top of what is under somebody, no further down than so many blocks, or not a number. */
	private double under(Entity who, int deep) {
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		double best = Double.NaN;
		double half = who.getBbWidth() / 2 - 0.02;
		for (int corner = 0; corner < 4; corner++) {
			int x = (int) Math.floor(who.getX() + (corner % 2 == 0 ? half : -half)), z = (int) Math.floor(who.getZ() + (corner < 2 ? half : -half));
			if (!level.hasChunk(x >> 4, z >> 4)) {
				continue;
			}
			for (int y = (int) Math.floor(who.getY() + 0.01); y > who.getY() - deep; y--) {
				var shape = level.getBlockState(at.set(x, y, z)).getCollisionShape(level, at);
				double top = shape.isEmpty() ? Double.NaN : y + shape.max(net.minecraft.core.Direction.Axis.Y);
				if (top == top && top < who.getY() + 0.3) {
					best = best == best ? Math.max(best, top) : top;
					break;
				}
			}
		}
		return best;
	}

	/** Whether somebody is under the roof of something people built. */
	private boolean indoors(ServerPlayer player) {
		if (level.canSeeSky(BlockPos.containing(player.getEyePosition()))) {
			return false;
		}
		CopySites sites = CopyWorlds.sites(FirstFlight.COPY);
		if (sites == null) {
			return false;
		}
		for (CopySites.Placed placed : sites.near(player.getBlockX(), player.getBlockZ(), 90)) {
			if (player.getX() >= placed.x() && player.getX() < placed.x() + placed.width() && player.getZ() >= placed.z() && player.getZ() < placed.z() + placed.depth() && player.getY() >= placed.y() - 1 && player.getY() < placed.y() + placed.spec().sizeY()) {
				return true;
			}
		}
		return false;
	}

	// words and sounds

	private static void hint(ServerPlayer player, Rider rider) {
		if (!rider.hintedJump && rider.body.air > 20) {
			rider.hintedJump = true;
			Txt.actionBar(player, "&fNothing falls properly here. &7Keep hold of a jump and the wind keeps hold of you.");
		} else if (!rider.hintedHold && rider.body.way == Gust.Way.GLIDES && rider.body.air > 200) {
			rider.hintedHold = true;
			Txt.actionBar(player, "&7Let go to come down slowly. &fCrouch &7to come down now.");
		}
	}

	/** The air sings in somebody's ears for as long as they are carried. */
	private static void sing(ServerPlayer player, Rider rider) {
		if (!rider.sings && rider.body.air > 14 && rider.body.air < 100000) {
			rider.sings = true;
			player.connection.send(new net.minecraft.network.protocol.game.ClientboundSoundPacket(net.minecraft.core.registries.BuiltInRegistries.SOUND_EVENT.wrapAsHolder(net.minecraft.sounds.SoundEvents.ELYTRA_FLYING), net.minecraft.sounds.SoundSource.AMBIENT,
				player.getX(), player.getY(), player.getZ(), 0.22f, 0.8f, player.getRandom().nextLong()));
		}
	}

	private static void quiet(ServerPlayer player, Rider rider) {
		if (rider.sings) {
			rider.sings = false;
			player.connection.send(new net.minecraft.network.protocol.game.ClientboundStopSoundPacket(net.minecraft.sounds.SoundEvents.ELYTRA_FLYING.location(), net.minecraft.sounds.SoundSource.AMBIENT));
		}
	}

	/** Sand that runs along the ground in lines, and off the edge of every dune out into the air. */
	private void sand(ServerPlayer player, Rider rider, long now) {
		double share = blows(player.position());
		if (share <= 0 || rider.indoors) {
			return;
		}
		boolean plain = Viewers.bedrock(player);
		RandomSource random = level.getRandom();
		double swell = swell(now);
		Vec3 m = land.measure(player.position());
		for (int i = 0; i < 4 + 5 * share + 8 * swell; i++) {
			double c = m.x + random.nextDouble() * 46 - 30, s = m.z + random.nextDouble() * 44 - 22, run = 7 + 13 * random.nextDouble();
			int ci = (int) Math.floor(c), si = (int) Math.floor(s);
			double from = land.floor(ci, si, m.y + 9);
			if (Math.abs(from - m.y) > 26) {
				continue;
			}
			double to = land.floor((int) Math.floor(c + run), si, from + 2), drop = from - to;
			// Over an edge it goes on level and thins out. On the flat it keeps to the ground.
			double end = drop > 1.4 ? from - 0.3 - 0.12 * drop : to + 0.1 + 0.5 * random.nextDouble();
			Vec3 a = land.spot(c, from + 0.08, s), b = land.spot(c + run, end, s + random.nextDouble() - 0.5);
			int colour = random.nextInt(3) == 0 ? PALE : SAND;
			if (plain) {
				level.sendParticles(player, Viewers.dust(colour, 0.8f), false, false, a.x, a.y + 0.1, a.z, 1, 0.1, 0.05, 1.2, 0);
			} else {
				level.sendParticles(player, new TrailParticleOption(b, colour, (int) (run / (0.5 + 0.2 * swell))), false, false, a.x, a.y, a.z, 1, 0.02, 0.02, 0.02, 0);
			}
		}
		if (random.nextInt(26) == 0) {
			Acts.sound(level, player.position().add(random.nextDouble() * 12 - 6, 2, 9), "entity.breeze.idle_air", 0.24 + 0.3 * swell, 0.5 + 0.2 * random.nextDouble());
		}
	}

	// whatever else is loose

	private void loose(List<ServerPlayer> people) {
		Set<Entity> seen = new HashSet<>();
		for (ServerPlayer player : people) {
			for (Entity each : level.getEntities(player, player.getBoundingBox().inflate(44, 60, 44), other -> other instanceof ItemEntity || other instanceof Mob || other instanceof FallingBlockEntity || other instanceof AbstractArrow)) {
				if (!seen.add(each) || each.isPassenger() || each.isInWater()) {
					continue;
				}
				Vec3 m = land.measure(each.position());
				double open = blows(each.position()) * lee(each.position(), (int) Math.floor(m.x), (int) Math.floor(m.z), m.y);
				switch (each) {
					case ItemEntity item -> item(item, open);
					case FallingBlockEntity block -> block.setDeltaMovement(block.getDeltaMovement().x * 0.8, Math.max(block.getDeltaMovement().y, -0.16), -0.3 * open);
					case AbstractArrow arrow -> {
						if (arrow.getDeltaMovement().lengthSqr() > 0.05) {
							arrow.setDeltaMovement(arrow.getDeltaMovement().add(0, 0.08, -0.05 * open));
						}
					}
					case Mob mob -> mob(mob, open);
					default -> {
					}
				}
			}
		}
	}

	/** What was dropped hangs over the ground for a while and drifts, and then it lies. */
	private void item(ItemEntity item, double open) {
		boolean young = item.getAge() < 76 && open > 0.2;
		if (!young) {
			if (item.isNoGravity()) {
				item.setNoGravity(false);
			}
			return;
		}
		double under = under(item, 6), high = under == under ? item.getY() - under : 6;
		item.setNoGravity(true);
		item.setDeltaMovement(item.getDeltaMovement().x * 0.7, Math.clamp((0.5 - high) * 0.16, -0.1, 0.09), item.getDeltaMovement().z * 0.6 - 0.09 * open);
	}

	private void mob(Mob mob, double open) {
		if (mob.isNoGravity() || mob.isNoAi() || BossFight.of(mob) != null || mob.getNavigation() instanceof net.minecraft.world.entity.ai.navigation.FlyingPathNavigation) {
			return;
		}
		change(mob, Attributes.GRAVITY, WEIGHT, -0.052, AttributeModifier.Operation.ADD_VALUE);
		steps(mob);
		if (!mob.onGround() && open > 0.2) {
			Vec3 is = mob.getDeltaMovement();
			mob.setDeltaMovement(is.x, Math.max(is.y, -0.28), Math.max(is.z - 0.075 * open, -0.5));
		}
	}

	// the bar and the heave

	private void hold(ServerPlayer player, BlockPos bar) {
		Rider rider = riders.computeIfAbsent(player.getUUID(), id -> new Rider(player));
		if (rider.bar == null) {
			long left = HEAVE - Math.floorMod(level.getGameTime(), (long) HEAVE);
			Txt.actionBar(player, "&fYou have hold of the bar. &7It heaves in about " + Math.max(1, Math.round(left / 100.0) * 5) + " seconds and throws you the way you look.");
			Acts.sound(level, Vec3.atCenterOf(bar), "item.lead.tied", 1, 0.7);
		}
		rider.bar = bar.immutable();
	}

	private void holding(ServerPlayer player, Rider rider, double swell, long now) {
		if (!player.isAlive() || player.isSpectator() || !rider.bar.closerToCenterThan(player.position().add(0, 0.8, 0), ARM)) {
			rider.bar = null;
			if (player.isAlive() && rider.body.way != Gust.Way.THROWN) {
				Txt.actionBar(player, "&7You let go of the bar.");
			}
			return;
		}
		if (swell > 0.2 && now % 20 == 0) {
			Txt.actionBar(player, swell > 0.7 ? "&fHere it goes." : "&7It pulls. &fHold on.");
		}
	}

	/** Ropes hum, the wings creak, and then for a moment there is more under them than air. */
	private void heave(long now, List<ServerPlayer> people) {
		long t = Math.floorMod(now, (long) HEAVE);
		if (isStill()) {
			return;
		}
		Vec3 middle = land.spot(-10, 20, 0);
		List<ServerPlayer> near = people.stream().filter(player -> player.position().closerThan(middle, 210)).toList();
		if (near.isEmpty()) {
			return;
		}
		if (t == HEAVE - SWELLS) {
			near.forEach(player -> Acts.sound(level, toward(player, middle), "entity.breeze.inhale", 1.4, 0.5));
		} else if (t > HEAVE - SWELLS && t % 12 == 0) {
			double swell = swell(now);
			for (ServerPlayer player : near) {
				Acts.sound(level, toward(player, middle), t % 24 == 0 ? "block.wooden_trapdoor.open" : "item.lead.tied", 0.4 + 0.8 * swell, 0.5 + 0.3 * swell);
				Acts.sound(level, toward(player, middle), "block.note_block.didgeridoo", 0.3 + 0.7 * swell, 0.5 + 0.35 * swell);
			}
			for (int i = 0; i < 26; i++) {
				double s = level.getRandom().nextDouble() * 260 - 130;
				Vec3 a = land.spot(-24 - 6 * level.getRandom().nextDouble(), 0.3, s), b = land.spot(34, 1 + 5 * swell, s);
				for (ServerPlayer player : near) {
					if (!Viewers.bedrock(player)) {
						level.sendParticles(player, new TrailParticleOption(b, SAND, 34), true, false, a.x, a.y, a.z, 1, 0.1, 0.1, 0.1, 0);
					}
				}
			}
		} else if (t == 0) {
			for (ServerPlayer player : near) {
				Acts.sound(level, toward(player, middle), "entity.breeze.jump", 1.6, 0.5);
				Rider rider = riders.get(player.getUUID());
				if (rider != null && (rider.bar != null || player.isShiftKeyDown() && bar(player) != null) && !player.isSpectator()) {
					launch(player, rider);
				}
			}
		}
	}

	/** Where a sound of the machine comes from for somebody: its own place when that is near, and otherwise from that way. */
	private static Vec3 toward(ServerPlayer player, Vec3 middle) {
		Vec3 way = middle.subtract(player.position());
		return way.length() < 14 ? middle : player.position().add(way.normalize().scale(12));
	}

	private @Nullable BlockPos bar(ServerPlayer player) {
		for (BlockPos at : BlockPos.betweenClosed(player.blockPosition().offset(-2, -1, -2), player.blockPosition().offset(2, 2, 2))) {
			if (Rigging.isGrip(level.getBlockState(at))) {
				return at;
			}
		}
		return null;
	}

	/** Throws somebody. They are light as nothing and the air hardly holds them until they come down or hold a jump. */
	void launch(ServerPlayer player, Rider rider) {
		rider.bar = null;
		rider.body.thrown();
		Vec3 flies = thrown(player.getYRot(), player.getXRot());
		player.connection.resetFlyingTicks();
		if (Viewers.bedrock(player)) {
			rider.flown.thrown(flies.x, flies.y, flies.z, Gust.THROWN, Gust.SLIP);
			tell(player, rider.flown.go(new Gust.Turn(Gust.THROWN, Gust.SLIP, 0, 0), 0, 0, 0));
		} else {
			weigh(player, rider, Gust.THROWN, Gust.SLIP);
			player.connection.send(new ClientboundSetEntityMotionPacket(player.getId(), flies));
		}
		Vec3 at = player.position();
		Acts.sound(level, at, "item.trident.riptide_3", 1, 0.8);
		level.sendParticles(ParticleTypes.CLOUD, at.x, at.y + 0.6, at.z, 26, 0.5, 0.3, 0.5, 0.12);
		if (!rider.hintedBar) {
			rider.hintedBar = true;
			Txt.actionBar(player, "&fJump in the air &7to open your coat to the wind.");
		}
	}

	/** Somebody is blown off their feet: light from now on, and going this fast. */
	static void toss(ServerPlayer player, Vec3 speed) {
		OneGust gust = of(player.level());
		if (gust != null) {
			Rider rider = gust.riders.computeIfAbsent(player.getUUID(), id -> new Rider(player));
			rider.bar = null;
			if (Viewers.bedrock(player)) {
				rider.flown.thrown(speed.x, speed.y, speed.z, TOSSED, 1);
				tell(player, rider.flown.go(new Gust.Turn(TOSSED, 1, 0, 0), 0, 0, 0));
				return;
			}
			gust.weigh(player, rider, TOSSED, 1);
		}
		player.connection.send(new ClientboundSetEntityMotionPacket(player.getId(), speed));
	}
}
