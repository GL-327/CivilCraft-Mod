package com.civilcraft.world.copies.kinds;

import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.mobs.MobTiers;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.stats.damage.Strike;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.jspecify.annotations.Nullable;

/**
 * The Plummet: the bob on its line, come down to the top of the pyramid. It goes to and fro across the floor in great arcs and everything
 * leans after it, people as well. At the bottom of an arc it hangs back for a moment, over whoever it was meant for, and that is when it
 * can be hurt. At either end it is far off and high up and hits only ring on it. Now and then it lets go of its height and drops straight
 * down, and then it is stuck in the floor by its point.
 */
final class Plummet extends CopyBoss {
	private static final int BRONZE = 0xC9913F, SAND = 0xF1E8D4, RED = 0xB23A26;
	/** How far out it swings at most, how high it is there and how high its point is at the lowest. */
	static final double REACH = 27, HIGH = 13, LOW = 0.9;
	/** How near its middle somebody is hit when it comes by, and from which speed on it hurts. */
	static final double WIDE = 4.7, HURTS = 0.42;
	/** How far up the line is fixed that it seems to hang from. */
	private static final double PIVOT = 160;
	/** Ticks for one arc and for the rest at the end of it, in each phase. */
	private static final int[] ARC = {104, 90, 76}, HANG = {26, 22, 18};
	private static final int STUCK = 100, ROUND = 92;
	private static final double RING = 21.5, SAFE = 15.4;

	private enum Does {
		COMES, HANGS, SWINGS, HOVERS, FALLS, STUCK, RISES, ROUND
	}

	private final double reach;
	private final MobType hauler, roller;
	private final Set<UUID> met = new HashSet<>();
	private @Nullable Scene scene;
	private @Nullable DisplayElement bob, line, shadow;
	private Does does = Does.COMES;
	private @Nullable Does next;
	/** Where its point is, from the middle of the floor, and where it was a tick ago. */
	private Vec3 at, was, from, to;
	private double share = 0.5, turn;
	private int since, harder;
	private Vec3 lean = Vec3.ZERO;
	private long rang;

	Plummet(Copy copy, MobType body, MobType hauler, MobType roller, ServerLevel level, Vec3 centre, int participants) {
		super(copy, body, level, centre, participants, rare("pyramid_boning_rods", 0.06), rare("pyramid_paint_pot", 0.06));
		this.hauler = hauler;
		this.roller = roller;
		this.reach = room(level, centre);
		this.at = new Vec3(0, 74, 0);
		this.was = at;
		this.from = at;
		this.to = new Vec3(reach, high(1), 0);
		// It hangs on a line, so there is nothing to climb out of and nothing to get stuck in.
		emerge(0);
		selfMoving();
		move(looseStones(), 1.5, 9);
		move(redLines(), 1.4, 8);
		move(straightDown(), 1.2, 17);
		move(round().fromPhase(2), 1.6, 21);
		move(rubble().fromPhase(2), 1.5, 12);
		phase(0.66, () -> {
			say("&6It has taken the measure of you. The arcs come quicker.");
			harder = 1;
			gather(hauler, 3);
		});
		phase(0.33, () -> {
			say("&6The line is as tight as it goes.");
			harder = 2;
			gather(roller, 3);
			Acts.sound(level(), centre(), "block.bell.resonate", 4, 0.5);
		});
	}

	/** How far it can swing round a place without going into a wall. */
	private static double room(ServerLevel level, Vec3 centre) {
		for (double far = REACH; far > 9; far -= 3) {
			boolean open = true;
			for (int i = 0; i < 8 && open; i++) {
				BlockPos side = BlockPos.containing(centre.add(Math.cos(i * Math.PI / 4) * far, 1.5, Math.sin(i * Math.PI / 4) * far));
				open = level.getBlockState(side).getCollisionShape(level, side).isEmpty() && level.getBlockState(side.above(5)).getCollisionShape(level, side.above(5)).isEmpty();
			}
			if (open) {
				return far;
			}
		}
		return 9;
	}

	private double high(double out) {
		return LOW + HIGH * reach / REACH * out * out;
	}

	private int step() {
		return Math.min(2, harder);
	}

	// where it is

	/** How far along an arc it is, from -1 where it sets off to 1 where it ends. It is slow at both ends and slowest in the middle. */
	static double along(double u) {
		return Math.signum(u) * Math.sin(Math.PI / 2 * Math.pow(Math.min(1, Math.abs(u)), 1.7));
	}

	@Override
	protected void dress() {
		hideBody(boss());
		boss().setNoAi(true);
		boss().setNoGravity(true);
		scene = Scene.at(level(), centre()).budget(SceneVfx.Kind.ESSENTIAL, 3);
		line = scene.add(Displays.viewRange(Displays.skyLit(Displays.block(Blk.of("black_concrete"), Xf.identity().scale(0.001f))), 6));
		bob = scene.add(Displays.viewRange(Displays.skyLit(Displays.item(PlumbSight.stack("bob", 0xFFFFFF), Xf.identity().scale(0.001f))), 6));
		shadow = scene.add(Displays.skyLit(Displays.item(Fx.stack("floor_disc_fill", 0x120C04), Xf.identity().scale(0.001f))));
		scene.start();
		Scene own = scene;
		onCleanup(own::stop);
		say("&6The bob has come down to have a look.");
		Acts.sound(level(), centre().add(0, 20, 0), "entity.breeze.slide", 5, 0.5);
		place();
	}

	@Override
	protected void tickBody() {
		since++;
		was = at;
		switch (does) {
			case COMES -> {
				double u = Math.min(1, since / 64.0), eased = 1 - (1 - u) * (1 - u);
				at = from.lerp(to, eased);
				if (since >= 64) {
					hang();
				}
			}
			case HANGS -> {
				if (since >= HANG[step()]) {
					go(Does.SWINGS);
					met.clear();
					Acts.sound(level(), world(at), "entity.breeze.slide", 4, 0.55);
				}
			}
			case SWINGS -> {
				double u = Math.min(1, since / (double) ARC[step()] * 2 - 1), out = along(u), k = out < 0 ? share * (1 + out) : share + (1 - share) * out;
				at = new Vec3(from.x + (to.x - from.x) * k, high(out), from.z + (to.z - from.z) * k);
				if (since == ARC[step()] / 2) {
					Acts.sound(level(), world(at), "block.bell.resonate", 1.4, 0.7);
				}
				if (since >= ARC[step()]) {
					if (next == null) {
						hang();
					} else {
						Does then = next;
						next = null;
						from = at;
						go(then);
						if (then == Does.ROUND) {
							turn = Math.atan2(at.z, at.x);
							met.clear();
						}
					}
				}
			}
			case HOVERS -> hover();
			case FALLS -> {
				at = from.lerp(to, Math.pow(Math.min(1, since / 5.0), 2));
				if (since >= 5) {
					land();
				}
			}
			case STUCK -> {
				if (since % 10 == 0) {
					level().sendParticles(new DustParticleOptions(SAND, 1.6f), world(at).x, centre().y + 0.6, world(at).z, 8, 1.4, 0.2, 1.4, 0);
				}
				if (since >= STUCK) {
					from = at;
					Vec3 flat = new Vec3(at.x, 0, at.z);
					Vec3 way = flat.lengthSqr() < 1 ? new Vec3(1, 0, 0) : flat.normalize();
					to = new Vec3(way.x * reach, high(1), way.z * reach);
					go(Does.RISES);
					Acts.sound(level(), world(at), "block.deepslate.break", 3, 0.5);
				}
			}
			case RISES -> {
				double u = Math.min(1, since / 26.0);
				at = from.lerp(to, u * u * (3 - 2 * u));
				if (since >= 26) {
					hang();
				}
			}
			case ROUND -> {
				double u = Math.min(1, Math.max(0, since - 34) / (double) ROUND), eased = u * u * (3 - 2 * u), a = turn + eased * Math.PI * 2.5, out = Math.min(reach, RING);
				double in = Math.min(1, since / 30.0);
				Vec3 on = new Vec3(Math.cos(a) * out, LOW + 0.4 + (1 - in) * (from.y - LOW), Math.sin(a) * out);
				at = in < 1 ? new Vec3(from.x + (on.x - from.x) * in, on.y, from.z + (on.z - from.z) * in) : on;
				if (since >= 34 + ROUND) {
					Vec3 way = new Vec3(at.x, 0, at.z).normalize();
					from = at;
					to = new Vec3(way.x * reach, high(1), way.z * reach);
					go(Does.RISES);
				}
			}
		}
		meet();
		boss().teleportTo(world(at).x, world(at).y - 0.4, world(at).z);
		drag();
		place();
	}

	private void go(Does what) {
		does = what;
		since = 0;
	}

	/** It stops at the end of an arc, picks somebody and shows where it will come by. */
	private void hang() {
		go(Does.HANGS);
		List<ServerPlayer> people = present().stream().filter(player -> !player.isSpectator() && player.isAlive()).toList();
		Vec3 over = people.isEmpty() ? Vec3.ZERO : people.get(boss().getRandom().nextInt(people.size())).position().subtract(centre()).multiply(1, 0, 1);
		if (over.length() > reach * 0.72) {
			over = over.normalize().scale(reach * 0.72);
		}
		from = new Vec3(at.x, 0, at.z);
		Vec3 way = over.subtract(from).normalize();
		// Out on the other side of whoever it is, as far from the middle as it can go.
		double b = over.dot(way), far = -b + Math.sqrt(Math.max(0, b * b - over.lengthSqr() + reach * reach));
		to = over.add(way.scale(far));
		share = Math.clamp(over.distanceTo(from) / Math.max(1, to.distanceTo(from)), 0.3, 0.7);
		Telegraph lane = Telegraph.line(level(), world(from).multiply(1, 0, 1).add(0, centre().y, 0), world(to).multiply(1, 0, 1).add(0, centre().y, 0), 2 * WIDE - 1, HANG[step()] + 8, BRONZE);
		mark(lane, () -> { });
	}

	/** Over somebody, high up. Then it lets go. */
	private void hover() {
		ServerPlayer near = present().stream().filter(player -> !player.isSpectator() && player.isAlive()).min(java.util.Comparator.comparingDouble(player -> player.position().subtract(world(at)).horizontalDistanceSqr())).orElse(null);
		if (since < 30) {
			Vec3 over = near == null ? Vec3.ZERO : near.position().subtract(centre()).multiply(1, 0, 1);
			if (over.length() > reach) {
				over = over.normalize().scale(reach);
			}
			Vec3 want = new Vec3(over.x, HIGH * 1.35, over.z);
			at = at.lerp(want, 0.16);
			return;
		}
		if (since == 30) {
			Vec3 spot = world(at).multiply(1, 0, 1).add(0, centre().y, 0);
			Telegraph mark = Telegraph.circle(level(), spot, 5.6, 25, RED);
			mark(mark, () -> { });
			Acts.sound(level(), world(at), "block.chain.break", 4, 0.5);
		}
		at = at.add(0, Math.sin(since * 1.9) * 0.05, 0);
		if (since >= 50) {
			from = at;
			to = new Vec3(at.x, -2.2, at.z);
			go(Does.FALLS);
		}
	}

	private void land() {
		go(Does.STUCK);
		Vec3 spot = world(at).multiply(1, 0, 1).add(0, centre().y, 0);
		for (ServerPlayer player : present()) {
			double far = player.position().subtract(spot).horizontalDistance();
			if (far < 5.8 && Math.abs(player.getY() - spot.y) < 6 && !player.isSpectator()) {
				strike(player, 19, player.position().subtract(spot), 1.2);
			}
		}
		// What it hits jumps up round it, a moment later. Close to it there is nothing left to jump.
		Telegraph ring = Telegraph.ring(level(), spot, 6.4, 12.5, 18, SAND);
		mark(ring, () -> {
			hit(ring, pct(10), 0.9, spot);
			Sfx.circle(level(), spot.add(0, 0.3, 0), 9.5, new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:pyramid_core")), 70);
			Acts.sound(level(), spot, "block.deepslate.place", 3, 0.5);
		});
		com.civilcraft.vfx.Erupt.spikes(level(), spot, 5, 9, Blk.of("cc:pyramid_core"), new com.civilcraft.vfx.Erupt.Options(2.2f, 1.1f, 16, 8));
		Acts.sound(level(), spot, "entity.generic.explode", 3, 0.6);
		Acts.sound(level(), spot, "block.bell.use", 4, 0.5);
		say("&6It has its point in the floor. &fNow.");
	}

	/** Whoever is in the way of it while it is quick. */
	private void meet() {
		Vec3 went = at.subtract(was).multiply(1, 0, 1);
		if (went.length() < HURTS || does != Does.SWINGS && does != Does.ROUND) {
			return;
		}
		Vec3 here = world(at);
		for (ServerPlayer player : present()) {
			double up = player.getY() - here.y;
			if (!player.isSpectator() && up > -3.4 && up < 20 && player.position().subtract(here).horizontalDistance() < WIDE && met.add(player.getUUID())) {
				Vec3 off = player.position().subtract(here).multiply(1, 0, 1);
				strike(player, does == Does.ROUND ? 14 : 13, went.normalize().add(off.lengthSqr() < 0.01 ? Vec3.ZERO : off.normalize()), 1.1);
				if (does == Does.ROUND) {
					after(24, () -> met.remove(player.getUUID()));
				}
			}
		}
	}

	private void strike(ServerPlayer player, double percent, Vec3 way, double hard) {
		Damage.deal(player, boss(), Hit.mob(damage(pct(percent))).knockback(0));
		Vec3 push = way.multiply(1, 0, 1).lengthSqr() < 0.01 ? new Vec3(1, 0, 0) : way.multiply(1, 0, 1).normalize();
		// Never over the edge: towards the middle when that is the nearer way off.
		Vec3 out = player.position().subtract(centre()).multiply(1, 0, 1);
		if (out.length() > 30 && out.dot(push) > 0) {
			push = out.normalize().scale(-1);
		}
		player.setDeltaMovement(push.x * hard, 0.42, push.z * hard);
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
		Acts.sound(level(), player.position(), "block.bell.use", 2, 0.5);
		Acts.sound(level(), player.position(), "entity.player.attack.knockback", 2, 0.6);
	}

	/** Everything on the floor leans to where it is. While it is stuck, down is down. */
	private void drag() {
		Vec3 want = does == Does.STUCK || does == Does.COMES || does == Does.HOVERS || does == Does.FALLS ? Vec3.ZERO : new Vec3(at.x / reach, 0, at.z / reach).scale(does == Does.ROUND ? 0.85 : 1);
		lean = lean.lerp(want, 0.12);
		PlumbLine of = PlumbLine.of(level());
		if (of != null) {
			of.lend(centre(), lean);
		}
	}

	private Vec3 world(Vec3 local) {
		return centre().add(local);
	}

	private void place() {
		if (scene == null || scene.isEnded() || bob == null || line == null || shadow == null) {
			return;
		}
		int age = scene.age();
		if (age % 2 != 0) {
			return;
		}
		Vec3 up = new Vec3(0, PIVOT, 0).subtract(at).normalize(), tip = at.subtract(was).multiply(-0.09, 0, -0.09);
		// It hangs back behind its own line when it is quick.
		Vec3 axis = up.add(tip).normalize();
		Vec3 middle = at.add(axis.scale(PlumbSight.HIGH * 24 / 44)), top = at.add(axis.scale(PlumbSight.HIGH - 0.4)), end = top.add(up.scale(330));
		int glide = age == 0 ? 0 : 2;
		scene.tween(bob, Xf.at(middle).rotate(new Quaternionf().rotationTo(0, 1, 0, (float) axis.x, (float) axis.y, (float) axis.z)).rotY(age * (does == Does.ROUND ? 5f : 0.8f) % 360).scale(PlumbSight.SIZE), glide);
		scene.tween(line, Xf.at(top.add(end).scale(0.5)).aim(up.x, up.y, up.z).scale(0.45f, 0.45f, 330).centered(), glide);
		float wide = (float) (11 * (1 - Math.min(0.75, at.y / 60)));
		scene.tween(shadow, Xf.at(at.x, 0.07, at.z).rotX(90).scale(wide), glide);
		if (age % 4 == 0) {
			dust(axis);
		}
		if (does == Does.SWINGS && age % 8 == 0 && at.subtract(was).length() > 0.5) {
			Acts.sound(level(), world(at), "entity.breeze.slide", 2.4, 0.5);
		}
	}

	/** The bob and the line for those who see no displays. */
	private void dust(Vec3 axis) {
		Vec3 here = world(at);
		if (Viewers.bedrockNear(level(), here).isEmpty()) {
			return;
		}
		double[][] rings = {{1, 0.8}, {5, 3.0}, {9, 4.6}, {13, 5.2}, {17, 3.6}, {21, 1.6}};
		for (double[] ring : rings) {
			Viewers.ring(level(), here.add(axis.scale(ring[0])), ring[1], Viewers.dust(BRONZE, 2.6f), 5 + (int) (ring[1] * 2));
		}
		Viewers.line(level(), here.add(axis.scale(22)), here.add(axis.scale(52)), Viewers.dust(0x2A2018, 2f), 2.5);
	}

	// what it takes

	/** Low and slow it can be hurt, and with its point in the floor most of all. Anywhere else a hit only rings on it. */
	@Override
	protected double damageTakenScale() {
		if (does == Does.STUCK) {
			return 1.9;
		}
		return does == Does.SWINGS && at.y < LOW + 2.2 ? 1.5 : 0.4;
	}

	@Override
	protected void struck(Strike strike) {
		long now = level().getGameTime();
		if (now - rang > 9) {
			rang = now;
			Acts.sound(level(), world(at).add(0, 6, 0), "block.bell.use", 1.6, damageTakenScale() > 1 ? 0.55 : 1.5);
		}
	}

	@Override
	protected void onDefeat() {
		super.onDefeat();
		PlumbLine of = PlumbLine.of(level());
		if (of != null) {
			// As long as it takes until something hangs over this floor again, down stays where it belongs.
			of.rest(25 * 60 * 20);
		}
		Vec3 here = world(at);
		for (ServerPlayer player : level().players()) {
			com.civilcraft.core.text.Txt.send(player, "&6The bob has come to rest. &7Down is down, for as long as that lasts.");
		}
		Acts.sound(level(), here, "block.bell.resonate", 5, 0.5);
		Scene last = Scene.at(level(), centre()).budget(SceneVfx.Kind.ESSENTIAL, 2);
		var body = last.add(Displays.viewRange(Displays.skyLit(Displays.item(PlumbSight.stack("bob", 0xFFFFFF), Xf.at(at.add(0, PlumbSight.HIGH * 24 / 44, 0)).scale(PlumbSight.SIZE))), 6));
		var cord = last.add(Displays.viewRange(Displays.skyLit(Displays.block(Blk.of("black_concrete"), Xf.at(at.add(0, PlumbSight.HIGH + 165, 0)).scale(0.45f, 330, 0.45f).centered())), 6));
		Vec3 low = new Vec3(0, LOW + 1, 0);
		last.at(1, () -> {
			last.tween(body, Xf.at(low.add(0, PlumbSight.HIGH * 24 / 44, 0)).scale(PlumbSight.SIZE), 60);
			last.tween(cord, Xf.at(low.add(0, PlumbSight.HIGH + 165, 0)).scale(0.45f, 330, 0.45f).centered(), 60);
		});
		last.at(100, () -> {
			last.tween(body, Xf.at(low.add(0, 160, 0)).scale(PlumbSight.SIZE), 160);
			last.tween(cord, Xf.at(low.add(0, 160 + PlumbSight.HIGH / 2 + 165, 0)).scale(0.45f, 330, 0.45f).centered(), 160);
		});
		last.lifetime(262).start();
	}

	/** Some of the copy's own come up over the edge to see what the noise is. */
	private void gather(MobType type, int count) {
		for (Vec3 spot : round(centre(), count, Math.min(12, reach * 0.6), boss().getRandom().nextDouble() * 6)) {
			var mob = Mobs.spawn(type, level(), spot.add(0, 0.3, 0), owner());
			Mobs.setLevel(mob, copy.mobLevel(), MobTiers.maxHp(type.maxHp(), copy.mobLevel(), 1) / 4);
		}
	}

	// what it does besides

	private Vec3 flat(Vec3 spot) {
		return new Vec3(spot.x, centre().y, spot.z);
	}

	/** Which way things would slide now, or the way it is about to swing. */
	private Vec3 downhill() {
		Vec3 way = lean.length() > 0.25 ? lean : to.subtract(from).multiply(1, 0, 1);
		return way.lengthSqr() < 1.0E-4 ? new Vec3(1, 0, 0) : way.normalize();
	}

	/** Stones that stood on the floor go off down the slope, one through each person and two more beside them. */
	private Move looseStones() {
		return Move.of("Loose Stones", (fight, target, windup) -> {
			Vec3 way = downhill(), side = new Vec3(-way.z, 0, way.x);
			List<Vec3> through = new ArrayList<>(everyone());
			for (int i = 0; i < 2 + step(); i++) {
				through.add(target.position().add(side.scale((i % 2 == 0 ? 1 : -1) * (7 + 3.5 * i))));
			}
			for (int i = 0; i < Math.min(9, through.size()); i++) {
				Vec3 off = flat(through.get(i)).subtract(centre());
				Vec3 start = centre().add(side.scale(off.dot(side))).add(way.scale(-reach - 3)), stop = start.add(way.scale(2 * reach + 6));
				int ticks = (int) windup + i % 3 * 7;
				Telegraph mark = Telegraph.line(level(), start, stop, 4.4, ticks, SAND);
				boolean white = i % 2 == 0;
				float yaw = (float) Math.toDegrees(Math.atan2(way.x, way.z));
				Scene slide = Scene.at(level(), start).budget(SceneVfx.Kind.COSMETIC, 1);
				var stone = slide.add(Displays.viewRange(Displays.skyLit(Displays.item(PlumbSight.stack(white ? "stone" : "stone_rough", 0xFFFFFF), Xf.at(0, 0, 0).rotY(yaw).scale(0.001f))), 2));
				slide.at(2, () -> slide.tween(stone, Xf.identity().rotY(yaw).scale(2.7f), 6));
				slide.at(ticks - 2, () -> slide.tween(stone, Xf.at(way.scale(2 * reach + 6)).rotY(yaw).scale(2.7f), 13));
				slide.at(ticks + 12, () -> slide.tween(stone, Xf.at(way.scale(2 * reach + 9)).rotY(yaw).scale(0.001f), 6));
				slide.lifetime(ticks + 20).start();
				fight.mark(mark, () -> {
					fight.hit(mark, pct(12), 0.9, start);
					Sfx.line(level(), start.add(0, 0.2, 0), stop.add(0, 0.2, 0), new DustParticleOptions(SAND, 1.8f), 1.2);
					Acts.sound(level(), start.add(way.scale(reach)), "block.grindstone.use", 3, 0.5);
				});
			}
			Acts.sound(level(), target.position(), "block.deepslate.step", 3, 0.5);
		});
	}

	/** Chalk lines are snapped across the floor in red, two through everybody and at right angles. It wants this square. */
	private Move redLines() {
		return Move.of("Set Square", (fight, target, windup) -> {
			double turned = boss().getRandom().nextDouble() * Math.PI / 2;
			Vec3 a = new Vec3(Math.cos(turned), 0, Math.sin(turned)), b = new Vec3(-a.z, 0, a.x);
			int i = 0;
			for (Vec3 person : everyone()) {
				Vec3 through = flat(person);
				for (Vec3 way : List.of(a, b)) {
					Vec3 start = through.subtract(way.scale(20)), stop = through.add(way.scale(20));
					Telegraph mark = Telegraph.line(level(), start, stop, 1.8, (int) windup + (way == b ? 9 : 0), RED);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(11), 0.2, through);
						Sfx.line(level(), start.add(0, 0.1, 0), stop.add(0, 0.1, 0), new DustParticleOptions(RED, 1.6f), 0.4);
						Acts.sound(level(), through, "entity.fishing_bobber.throw", 2, 1.4);
					});
				}
				if (++i >= 6) {
					break;
				}
			}
			Acts.sound(level(), target.position(), "block.tripwire.attach", 3, 0.6);
		});
	}

	/** At the end of this arc it does not turn back. It comes over somebody and drops. */
	private Move straightDown() {
		return Move.of("Straight Down", (fight, target, windup) -> {
			next = Does.HOVERS;
			Acts.sound(level(), world(at), "block.chain.place", 3, 0.5);
		}).when(fight -> next == null && (does == Does.SWINGS || does == Does.HANGS));
	}

	/** It goes round the edge once and a bit more, low down. In the middle there is nothing but wind. */
	private Move round() {
		return Move.of("Round It Goes", (fight, target, windup) -> {
			next = Does.ROUND;
			say("&6It is going to go round. &7Stand in the middle.");
			int wait = Math.max(0, does == Does.SWINGS ? ARC[step()] - since : HANG[step()] - since + ARC[step()]);
			fight.after(wait, () -> {
				Telegraph ring = Telegraph.ring(level(), centre(), Math.min(SAFE, reach * 0.6), Math.min(28, reach + 2), 34, BRONZE);
				fight.mark(ring, () -> Acts.sound(level(), centre(), "item.trident.riptide_3", 3, 0.5));
			});
		}).when(fight -> next == null && reach > 18 && (does == Does.SWINGS || does == Does.HANGS));
	}

	/** What nobody has set yet comes down where people stand. */
	private Move rubble() {
		return circles("Unset", SAND, 3, 12, Blk.of("cc:pyramid_core"), target -> {
			List<Vec3> spots = new ArrayList<>();
			for (Vec3 person : everyone()) {
				spots.add(flat(person));
			}
			round(target.position(), 4 + step(), 6.5, boss().getRandom().nextDouble() * 6).forEach(spot -> spots.add(flat(spot)));
			return spots;
		});
	}
}
