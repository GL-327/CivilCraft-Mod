package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.stats.damage.Strike;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Erupt;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.piece.Elephant;
import com.civilcraft.world.copies.piece.ElephantBlocks;
import com.mojang.math.Transformation;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.jspecify.annotations.Nullable;

/**
 * The Painted Bull: the head of the column, twice the size of the rest, with a bell in the tower on his back. He is a board like all of them. From
 * the side he is whole and as flat as the sign, and nothing that is thrown at a picture does anything to it. From the front and from behind there
 * is only the edge of the board, and that is wood. His shadow lies along the edge, so whoever stands in it can hit him, and whoever stands in it
 * is in his way. When he has been hurt he turns his side to whoever did it.
 */
final class PaintedBull extends CopyBoss {
	private static final int GOLD = 0xE8B84C, GREY = 0x9A8A92, PINK = 0xD9A3A0, SNOW = 0xEFF5FB, RED = 0xB8322A, CLOTH = 0x9C1F1A;
	private static final ParticleOptions FLAKES = new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState());
	/** How many times as large he is as the others. */
	static final double SIZE = 2;
	/** How far from the middle of the place his own middle ever gets, and how wide the shadow of him is that he can be hit from. */
	static final double ROAM = 15, EDGE = 5.2;
	/** How much of his health he loses from one side before he turns it away, and for how long he stands like that. */
	private static final double ENOUGH = 0.024;
	private static final int HOLDS = 120;
	/** Degrees he turns in a tick when he turns away, by how far the fight has got. */
	private static final double[] TURNS = {1.5, 1.9, 2.3};

	private enum Does {
		COMES, STANDS, AIMS, CHARGES, LIES, SPINS, WALKS
	}

	private final MobType hand;
	private final Set<UUID> met = new HashSet<>();
	private final Map<UUID, Long2ObjectOpenHashMap<BlockState>> told = new HashMap<>();
	private final List<DisplayElement> parts = new ArrayList<>();
	private @Nullable Scene scene;
	private @Nullable DisplayElement bell, belfry, shadow;
	private Does does = Does.COMES;
	/** Where the ground under his middle is from the middle of the place, which way he stands and how far he has walked in strides. */
	private Vec3 at = new Vec3(-78, 0, 44), from = at, to = Vec3.ZERO;
	private double heading, begin, aim, steps, swing, ring;
	private int since, holds, harder, lasts = 20;
	private double hurt, health = 1;
	private @Nullable UUID by;
	private long knocked, sung, shown;

	PaintedBull(Copy copy, MobType body, MobType hand, ServerLevel level, Vec3 centre, int participants) {
		super(copy, body, level, centre, participants, rare("crossing_harness_bell", 0.06), rare("crossing_blister", 0.06));
		this.hand = hand;
		emerge(0);
		selfMoving();
		move(straightOn(), 1.7, 8);
		move(broadSide(), 1.6, 13);
		move(bell(), 1.4, 12);
		move(feet(), 1.4, 9);
		move(offTheWall().fromPhase(2), 2.1, 15);
		move(roundHeGoes().fromPhase(3), 1.8, 24);
		phase(0.62, () -> {
			say("&6The paint comes up in blisters. &7There is wood under it.");
			harder = 1;
			call(hand, 3, 14);
			blister();
		});
		phase(0.30, () -> {
			say("&6The bell will not stop now.");
			harder = 2;
			call(hand, 4, 14);
			blister();
			Acts.sound(level(), top(), "block.bell.resonate", 6, 0.5);
		});
	}

	private double speed() {
		return TURNS[Math.min(2, harder)];
	}

	private Vec3 world(Vec3 local) {
		return centre().add(local);
	}

	/** Where a place on him is in the world. All places on him are written at the size of the others. */
	private Vec3 on(double a, double h, double b) {
		return world(at).add(Elephant.place(heading, 0, a * SIZE, h * SIZE, b * SIZE));
	}

	private Vec3 top() {
		return on(-7.5, 68, 0);
	}

	/** Where somebody is from him: forward, up and to his right, in blocks. */
	private Vec3 from(Vec3 place) {
		return Elephant.on(heading, 0, place.subtract(world(at)));
	}

	private List<ServerPlayer> people() {
		return present().stream().filter(player -> !player.isSpectator() && player.isAlive()).toList();
	}

	private @Nullable ServerPlayer nearest() {
		return people().stream().min(Comparator.comparingDouble(player -> player.position().distanceToSqr(world(at)))).orElse(null);
	}

	// what he does

	/** He looks at somebody, and that is the moment to hit him. Then he goes where he has looked. */
	private Move straightOn() {
		return Move.of("Straight On", (fight, target, windup) -> {
			if (busy()) {
				return;
			}
			Vec3 way = target.position().subtract(world(at)).multiply(1, 0, 1);
			way = way.lengthSqr() < 1 ? new Vec3(Math.cos(heading), 0, Math.sin(heading)) : way.normalize();
			// Through whoever it is and as far on as there is room.
			double b = at.multiply(1, 0, 1).dot(way), far = -b + Math.sqrt(Math.max(0, b * b - at.horizontalDistanceSqr() + ROAM * ROAM));
			aims(way, windup);
			from = at;
			to = at.add(way.scale(Math.max(10, far)));
			Telegraph lane = Telegraph.line(level(), flat(at.add(way.scale(-20))), flat(to.add(way.scale(26))), 10, windup, RED);
			fight.mark(lane, () -> {
				go(Does.CHARGES);
				met.clear();
				Acts.sound(level(), on(24, 30, 0), "entity.ravager.roar", 5, 0.5);
			});
			Acts.sound(level(), on(24, 34, 0), "entity.breeze.inhale", 4, 0.5);
			Acts.sound(level(), top(), "block.bell.use", 3, 0.7);
		});
	}

	/** He goes round once on the spot like a door, and all of it is door but for the place under his belly. */
	private Move broadSide() {
		return Move.of("Broad Side", (fight, target, windup) -> {
			if (busy()) {
				return;
			}
			stay(windup);
			Telegraph band = Telegraph.ring(level(), flat(at), 9, 34, windup, GOLD);
			fight.mark(band, () -> {
				go(Does.SPINS);
				begin = heading;
				met.clear();
				Acts.sound(level(), on(0, 12, 0), "entity.breeze.slide", 5, 0.5);
			});
			say("&6He swings round. &fGet under him or get away.");
			Acts.sound(level(), on(0, 20, 0), "block.wooden_door.open", 5, 0.5);
		});
	}

	/** Three strokes. Each is a band of ground that jumps, and the next is where the last one was not. */
	private Move bell() {
		return Move.of("The Bell", (fight, target, windup) -> {
			if (does == Does.SPINS || does == Does.WALKS) {
				return;
			}
			stay(windup + 48);
			double[][] bands = {{0, 12}, {12, 24}, {24, 38}};
			int first = boss().getRandom().nextInt(3), way = boss().getRandom().nextBoolean() ? 1 : 2;
			Vec3 middle = flat(at);
			for (int i = 0; i < 3; i++) {
				double[] band = bands[(first + i * way) % 3];
				fight.after(1 + i * 17, () -> {
					Telegraph mark = band[0] == 0 ? Telegraph.circle(level(), middle, band[1], windup, GOLD) : Telegraph.ring(level(), middle, band[0], band[1], windup, GOLD);
					fight.mark(mark, () -> {
						ring = 1;
						fight.hit(mark, pct(11), 0.7, middle);
						double r = (band[0] + band[1]) / 2;
						Sfx.circle(level(), middle.add(0, 0.3, 0), Math.max(3, r), FLAKES, (int) (20 + r * 5));
						Sfx.circle(level(), middle.add(0, 0.3, 0), band[1] - 0.5, new DustParticleOptions(GOLD, 2f), (int) (20 + band[1] * 4));
						Acts.sound(level(), top(), "block.bell.use", 7, 0.5);
						Acts.sound(level(), middle, "block.bell.resonate", 2, 0.5);
					});
				});
			}
		});
	}

	/** Feet come down where people are, out of nowhere, and they are the size of a cart. */
	private Move feet() {
		return Move.of("Mind the Feet", (fight, target, windup) -> {
			stay(windup);
			List<Vec3> spots = new ArrayList<>(everyone());
			while (spots.size() < 5 + harder) {
				double turn = boss().getRandom().nextDouble() * Math.PI * 2, out = 8 + boss().getRandom().nextDouble() * 22;
				spots.add(centre().add(Math.cos(turn) * out, 0, Math.sin(turn) * out));
			}
			for (Vec3 spot : spots.subList(0, Math.min(8, spots.size()))) {
				Vec3 on = new Vec3(spot.x, centre().y, spot.z);
				Telegraph mark = Telegraph.circle(level(), on, 4.6, windup, GREY);
				leg(on, windup);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(13), 0.9, on);
					Erupt.spikes(level(), on, 4.6, 8, Blocks.SNOW_BLOCK.defaultBlockState(), new Erupt.Options(1.8f, 1.0f, 12, 6));
					Acts.sound(level(), on, "entity.ravager.step", 4, 0.5);
					Acts.sound(level(), on, "entity.generic.explode", 1.4, 0.6);
				});
			}
		});
	}

	/** What the bell shakes loose. It comes over the edge of the rock and goes straight across, and behind a board that is broad side on to it there is none. */
	private Move offTheWall() {
		return Move.of("Off the Wall", (fight, target, windup) -> {
			stay(windup);
			double x = Math.clamp(target.getX(), centre().x - 26, centre().x + 26);
			Vec3 a = new Vec3(x, centre().y, centre().z - 40), b = new Vec3(x, centre().y, centre().z + 38);
			Telegraph lane = Telegraph.line(level(), a, b, 15, windup, SNOW);
			for (int i = 0; i < windup; i += 6) {
				fight.after(i, () -> {
					Acts.sound(level(), a.add(0, 14, 0), "block.powder_snow.break", 4, 0.5);
					level().sendParticles(FLAKES, a.x, a.y + 10, a.z, 40, 5, 6, 1, 0.1);
				});
			}
			say("&bThe bell has brought something down. &fStand behind him.");
			fight.mark(lane, () -> {
				for (int i = 0; i < 16; i++) {
					double z = a.z + i * 5;
					fight.after(i, () -> {
						level().sendParticles(FLAKES, a.x, a.y + 1.4, z, 70, 4, 1.2, 1.5, 0.25);
						level().sendParticles(ParticleTypes.CLOUD, a.x, a.y + 2, z, 8, 4, 1.2, 1, 0.1);
						Acts.sound(level(), new Vec3(a.x, a.y, z), "block.snow.break", 3, 0.5);
					});
				}
				for (ServerPlayer player : people()) {
					if (Math.abs(player.getX() - x) < 7.5 && Math.abs(player.getZ() - centre().z) < 42 && player.getY() < centre().y + 8 && !behind(player.position())) {
						fight.after((int) Math.max(1, (player.getZ() - a.z) / 5), () -> {
							Damage.deal(player, boss(), Hit.mob(damage(pct(13))).knockback(0));
							push(player, new Vec3(0, 0, player.getZ() > centre().z + 24 ? 0.2 : 1.5), 0.3);
							player.setTicksFrozen(Math.min(138, player.getTicksFrozen() + 90));
						});
					}
				}
			});
		});
	}

	/** He goes round the place at a walk, along the edge of it, and does not look where he puts his feet. From in front and from behind he is wood. */
	private Move roundHeGoes() {
		return Move.of("Round He Goes", (fight, target, windup) -> {
			if (busy()) {
				return;
			}
			double turn = Math.atan2(at.z, at.x);
			Vec3 start = new Vec3(Math.cos(turn) * 21, 0, Math.sin(turn) * 21);
			aims(new Vec3(-Math.sin(turn), 0, Math.cos(turn)), windup);
			from = at;
			to = start;
			begin = turn;
			Telegraph band = Telegraph.ring(level(), centre(), 15, 27, windup, RED);
			fight.mark(band, () -> {
				go(Does.WALKS);
				met.clear();
			});
			Acts.sound(level(), on(24, 34, 0), "entity.ravager.roar", 4, 0.6);
		});
	}

	private Vec3 flat(Vec3 local) {
		return new Vec3(centre().x + local.x, centre().y, centre().z + local.z);
	}

	private void go(Does what) {
		does = what;
		since = 0;
	}

	/** Whether he is in the middle of something that has to come to its end first. */
	private boolean busy() {
		return does != Does.STANDS;
	}

	/** Turns to a way within so many ticks. */
	private void aims(Vec3 way, int ticks) {
		begin = heading;
		aim = heading + Math.IEEEremainder(Math.atan2(way.z, way.x) - heading, Math.PI * 2);
		lasts = Math.max(8, ticks - 6);
		go(Does.AIMS);
	}

	/** Stands as he stands while something else goes on. */
	private void stay(int ticks) {
		if (does == Does.STANDS) {
			holds = Math.max(holds, ticks);
		}
	}

	// every tick

	@Override
	protected void dress() {
		hideBody(boss());
		boss().setNoAi(true);
		boss().setNoGravity(true);
		scene = Scene.at(level(), centre()).budget(SceneVfx.Kind.ESSENTIAL, 25);
		for (Elephant.Part part : Elephant.PARTS) {
			parts.add(scene.add(Displays.viewRange(Displays.skyLit(Displays.item(ProcessionSight.stack(part.model, part.dyed() ? CLOTH : 0xFFFFFF), Xf.identity().scale(0.001f))), 8)));
		}
		bell = scene.add(Displays.viewRange(Displays.skyLit(Displays.item(ProcessionSight.stack("bell", 0xFFFFFF), Xf.identity().scale(0.001f))), 8));
		belfry = scene.add(Displays.viewRange(Displays.skyLit(Displays.item(ProcessionSight.stack("belfry", 0xFFFFFF), Xf.identity().scale(0.001f))), 8));
		shadow = scene.add(Displays.viewRange(Displays.skyLit(Displays.item(Fx.stack("floor_disc_fill", 0x0C1420), Xf.identity().scale(0.001f))), 4));
		scene.start();
		Scene own = scene;
		onCleanup(() -> {
			own.stop();
			for (ServerPlayer player : level().players()) {
				Long2ObjectOpenHashMap<BlockState> had = told.remove(player.getUUID());
				if (had != null) {
					ProcessionBlocks.send(level(), player, had, new Long2ObjectOpenHashMap<>());
				}
			}
		});
		say("&6The head of the column has turned round to see what is keeping them.");
		Acts.sound(level(), centre().add(0, 40, 0), "block.bell.use", 6, 0.5);
		from = at;
		to = new Vec3(-6, 0, 6);
		heading = Math.atan2(to.z - from.z, to.x - from.x);
		place(0);
	}

	@Override
	protected void tickBody() {
		since++;
		Vec3 was = at;
		double stood = heading;
		switch (does) {
			case COMES -> {
				double u = Math.min(1, since / 110.0);
				at = from.lerp(to, u * (2 - u) * 0.5 + u * 0.5);
				if (since >= 110) {
					go(Does.STANDS);
				}
			}
			case STANDS -> stands();
			case AIMS -> {
				double u = Math.min(1, since / (double) lasts);
				heading = begin + (aim - begin) * u * u * (3 - 2 * u);
				if (casting() == null && since > lasts + 60) {
					go(Does.STANDS);
				}
			}
			case CHARGES -> charges();
			case LIES -> {
				if (since % 12 == 0) {
					level().sendParticles(FLAKES, on(20, 1, 0).x, centre().y + 1, on(20, 1, 0).z, 30, 3, 0.8, 3, 0.1);
				}
				if (since > 64 - harder * 8) {
					go(Does.STANDS);
					holds = 20;
				}
			}
			case SPINS -> {
				double u = Math.min(1, since / 46.0);
				heading = begin + Math.PI * 1.25 * u * u * (3 - 2 * u);
				sweeps();
				if (since >= 46) {
					go(Does.STANDS);
					holds = 30;
				}
			}
			case WALKS -> walks();
		}
		double moved = at.subtract(was).horizontalDistance() + Math.abs(Math.IEEEremainder(heading - stood, Math.PI * 2)) * 14;
		steps += moved / (Elephant.STRIDE * SIZE);
		swing += 0.10 + Math.min(0.12, moved * 0.1);
		ring = Math.max(0, ring - 0.02);
		footfalls(moved);
		body();
		looks();
		if (scene != null && !scene.isEnded() && scene.age() % 2 == 0) {
			place(3);
		}
		if (since % 5 == 0) {
			blocks();
		}
	}

	/** On his four feet: he keeps the side to whoever hurt him last, for a while, and then turns back to have a look. */
	private void stands() {
		double now = boss().getHealth() / boss().getMaxHealth();
		if (now < health) {
			hurt += health - now;
		}
		health = now;
		holds--;
		if (hurt > ENOUGH && by != null) {
			ServerPlayer who = people().stream().filter(player -> player.getUUID().equals(by)).findFirst().orElse(nearest());
			hurt = 0;
			if (who != null) {
				Vec3 way = who.position().subtract(world(at));
				double side = Math.atan2(way.z, way.x) + Math.PI / 2;
				// Whichever side is nearer.
				aim = heading + Math.IEEEremainder(side - heading, Math.PI);
				begin = heading;
				holds = HOLDS;
				Acts.sound(level(), on(0, 20, 0), "block.wooden_door.close", 5, 0.5);
				if (level().getGameTime() - shown > 200) {
					shown = level().getGameTime();
					say("&6He turns his side to you. &7From there he is only paint. &fGo round.");
				}
			}
		} else if (holds < 0) {
			ServerPlayer near = nearest();
			if (near != null) {
				Vec3 way = near.position().subtract(world(at));
				aim = heading + Math.IEEEremainder(Math.atan2(way.z, way.x) - heading, Math.PI * 2);
				holds = 60;
			}
		}
		double left = Math.IEEEremainder(aim - heading, Math.PI * 2), most = Math.toRadians(speed());
		heading += Math.clamp(left, -most, most);
		// Back towards the middle, a little at a time.
		if (at.horizontalDistance() > 4) {
			at = at.subtract(at.normalize().scale(0.05));
		}
	}

	private void charges() {
		double far = from.distanceTo(to), gone = Math.min(far, since < 10 ? 0.055 * since * since : 5.5 + (since - 10) * 1.15);
		at = from.lerp(to, gone / Math.max(1, far));
		for (ServerPlayer player : people()) {
			Vec3 off = from(player.position());
			if (Math.abs(off.z) < EDGE && off.x > -26 && off.x < 40 && off.y < 16 && met.add(player.getUUID())) {
				Damage.deal(player, boss(), Hit.mob(damage(pct(17))).knockback(0));
				double side = off.z >= 0 ? 1 : -1;
				push(player, new Vec3(-Math.sin(heading) * side, 0, Math.cos(heading) * side).scale(1.1), 0.5);
				Acts.sound(level(), player.position(), "entity.ravager.attack", 2, 0.5);
			}
		}
		if (since % 3 == 0) {
			Vec3 toes = on(16, 0, 0);
			level().sendParticles(FLAKES, toes.x, centre().y + 0.6, toes.z, 40, 3, 0.5, 3, 0.2);
		}
		if (gone >= far) {
			go(Does.LIES);
			hurt = 0;
			Vec3 head = on(26, 0, 0);
			Erupt.spikes(level(), new Vec3(head.x, centre().y, head.z), 6, 12, Blocks.SNOW_BLOCK.defaultBlockState(), new Erupt.Options(3f, 1.2f, 16, 8));
			Acts.sound(level(), head, "entity.generic.explode", 4, 0.5);
			say("&6He has run himself into the snow. &fNow, from behind.");
		}
	}

	/** Anybody a leg goes through while he turns on the spot. */
	private void sweeps() {
		for (ServerPlayer player : people()) {
			Vec3 off = from(player.position());
			double out = Math.abs(off.x);
			if (Math.abs(off.z) < 4.4 && out > 8.5 && out < 34 && off.y < 13 && met.add(player.getUUID())) {
				Damage.deal(player, boss(), Hit.mob(damage(pct(14))).knockback(0));
				double way = Math.signum(off.x);
				push(player, new Vec3(-Math.sin(heading) * way, 0, Math.cos(heading) * way), 0.45);
				Acts.sound(level(), player.position(), "block.wood.hit", 3, 0.5);
			}
		}
		if (since % 4 == 0) {
			for (int end = -1; end <= 1; end += 2) {
				Vec3 foot = on(end * 12, 0, 0);
				level().sendParticles(FLAKES, foot.x, centre().y + 0.5, foot.z, 30, 3, 0.4, 3, 0.2);
			}
		}
	}

	private void walks() {
		double in = Math.min(1, since / 24.0), speed = 0.42, turn = begin + Math.max(0, since - 12) * speed / 21;
		Vec3 onRing = new Vec3(Math.cos(turn) * 21, 0, Math.sin(turn) * 21);
		at = from.lerp(onRing, in * in * (3 - 2 * in));
		heading += Math.clamp(Math.IEEEremainder(turn + Math.PI / 2 - heading, Math.PI * 2), -0.06, 0.06);
		for (ServerPlayer player : people()) {
			Vec3 off = from(player.position());
			if (Math.abs(off.z) < EDGE && off.x > 6 && off.x < 38 && off.y < 14 && met.add(player.getUUID())) {
				Damage.deal(player, boss(), Hit.mob(damage(pct(15))).knockback(0));
				double side = off.z >= 0 ? 1 : -1;
				push(player, new Vec3(-Math.sin(heading) * side, 0, Math.cos(heading) * side), 0.5);
				after(50, () -> met.remove(player.getUUID()));
			}
		}
		if (since > 230) {
			from = at;
			go(Does.STANDS);
			holds = 40;
		}
	}

	private void push(ServerPlayer player, Vec3 way, double up) {
		Vec3 out = player.position().subtract(centre()).multiply(1, 0, 1);
		// Never over the edge of the road.
		Vec3 go = out.length() > 32 && out.dot(way) > 0 ? out.normalize().scale(-0.7) : way;
		player.setDeltaMovement(go.x, up, go.z);
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
	}

	/** The part of him that can be hit is wherever somebody stands nearest to his edge. */
	private void body() {
		ServerPlayer near = people().stream().min(Comparator.comparingDouble(player -> Math.abs(from(player.position()).z) + player.position().distanceTo(world(at)) * 0.2)).orElse(null);
		double a = near == null ? 20 : Math.clamp(from(near.position()).x, -25, 40);
		// Over the trunk there is nothing low enough to reach but the trunk.
		Vec3 spot = world(at).add(Elephant.place(heading, 0, a, 0, 0));
		boss().teleportTo(spot.x, centre().y, spot.z);
	}

	/** Whether somebody sees the edge of him and not the side: from in front or from behind, in his own shadow. */
	private boolean edge(Vec3 place) {
		Vec3 off = from(place);
		return Math.abs(off.x) > 7 && Math.abs(off.z) < Math.max(EDGE, Math.min(12, (Math.abs(off.x) - 26) * 0.36));
	}

	@Override
	public Vec3 openSide() {
		Vec3 before = world(at).add(Elephant.place(heading, 0, 16, 0, 0));
		return new Vec3(before.x, centre().y, before.z);
	}

	/** Whether he stands between somebody and the rock with his side to it. */
	private boolean behind(Vec3 place) {
		Vec3 a = on(-13, 0, 0), b = on(15, 0, 0);
		double t = Math.abs(b.x - a.x) < 1.0E-3 ? -1 : (place.x - a.x) / (b.x - a.x);
		return t > 0 && t < 1 && a.z + (b.z - a.z) * t < place.z - 0.5;
	}

	private void footfalls(double moved) {
		int beats = (int) Math.floor(steps * 4);
		if (beats == sung || moved < 0.02) {
			return;
		}
		sung = beats;
		double[] foot = Elephant.feet(steps)[Math.floorMod(-beats, 4)];
		Vec3 spot = on(foot[0], 0, foot[1]);
		Acts.sound(level(), spot, "entity.ravager.step", 4, 0.5);
		Acts.sound(level(), spot, "entity.generic.explode", 0.7, 0.5);
		level().sendParticles(FLAKES, spot.x, centre().y + 0.3, spot.z, 40, 2.6, 0.2, 2.6, 0.12);
		if (beats % 2 == 0) {
			Acts.sound(level(), top(), "block.bell.use", 1.6, 0.6);
		}
	}

	/** A word about where to stand, and gold dust along the shadow for those who see no displays. */
	private void looks() {
		if (since % 6 != 0) {
			return;
		}
		if (!Viewers.bedrockNear(level(), centre()).isEmpty()) {
			for (int end = -1; end <= 1; end += 2) {
				for (int side = -1; side <= 1; side += 2) {
					Vec3 a = world(at).add(Elephant.place(heading, 0, end * 8, 0.2, side * EDGE)), b = world(at).add(Elephant.place(heading, 0, end * 44, 0.2, side * EDGE));
					Viewers.line(level(), a, b, Viewers.dust(GOLD, 1.4f), 2.4);
				}
			}
		}
	}

	private void place(int glide) {
		if (scene == null || scene.isEnded() || shadow == null || bell == null || belfry == null) {
			return;
		}
		Quaternionf way = Elephant.stands(heading, 0);
		Elephant.Pin[] pins = Elephant.pose(steps, level().getGameTime() / 20.0);
		// He has his head down when he has run into something.
		double low = does == Does.LIES ? Math.min(1, since / 10.0) : 0;
		float size = (float) (Elephant.SIZE * SIZE);
		for (int i = 0; i < pins.length; i++) {
			Vec3 spot = at.add(Elephant.place(heading, 0, pins[i].a() * SIZE, pins[i].h() * SIZE, pins[i].b() * SIZE));
			tell(parts.get(i), spot, new Quaternionf(way).rotateZ((float) (pins[i].turn() - (i == 1 ? low * 0.16 : 0))), size, size, size, glide);
		}
		Vec3 tower = at.add(Elephant.place(heading, 0, -7.5 * SIZE, 59.2 * SIZE, 0));
		tell(belfry, tower, way, size, size, size, glide);
		float rings = (float) (Math.sin(swing * 2) * (0.16 + 0.5 * ring));
		tell(bell, at.add(Elephant.place(heading, 0, -7.5 * SIZE, 66.4 * SIZE, 0)), new Quaternionf(way).rotateX(rings), 9, 9, 9, glide);
		// The shadow of a board is as thin as the board.
		tell(shadow, at.add(0, 0.09, 0).add(Elephant.place(heading, 0, 6, 0, 0)), new Quaternionf(way).rotateX((float) Math.PI / 2), 96, (float) (EDGE * 2.1), 1, glide);
	}

	private static void tell(DisplayElement part, Vec3 at, Quaternionf turn, float x, float y, float z, int ticks) {
		Displays.tween(part, new Transformation(new Vector3f((float) at.x, (float) at.y, (float) at.z), turn, new Vector3f(x, y, z), new Quaternionf()), ticks);
	}

	/** All of him in blocks, as far up as the world goes, for everybody whose game shows no displays. */
	private void blocks() {
		for (ServerPlayer player : level().players()) {
			if (!Viewers.bedrock(player) || player.position().distanceTo(centre()) > 160) {
				continue;
			}
			Vec3 spot = world(at);
			Long2ObjectOpenHashMap<BlockState> now = ElephantBlocks.get().lay(new Vec3(Math.floor(spot.x) + 0.5, Math.floor(centre().y + 0.3), Math.floor(spot.z) + 0.5), heading, 0, steps, 0, SIZE, level().getMaxY() + 1);
			now.keySet().removeIf(key -> !ProcessionBlocks.free(level(), key));
			ProcessionBlocks.send(level(), player, told.getOrDefault(player.getUUID(), new Long2ObjectOpenHashMap<>()), now);
			told.put(player.getUUID(), now);
		}
	}

	/** One leg on its own, that comes down out of the air on a place and goes up again. */
	private void leg(Vec3 spot, int lands) {
		Scene own = Scene.at(level(), spot).budget(SceneVfx.Kind.COSMETIC, 2);
		boolean hind = boss().getRandom().nextBoolean();
		Quaternionf way = new Quaternionf().rotationY(boss().getRandom().nextFloat() * 6.28f);
		var shin = own.add(Displays.skyLit(Displays.item(ProcessionSight.stack(hind ? "shin_hind" : "shin_fore", 0xFFFFFF), Xf.identity().scale(0.001f))));
		var foot = own.add(Displays.skyLit(Displays.item(ProcessionSight.stack(hind ? "foot_hind" : "foot_fore", 0xFFFFFF), Xf.identity().scale(0.001f))));
		float size = Elephant.SIZE * 1.6f;
		for (int[] when : new int[][] {{Math.max(1, lands - 9), 26, 1}, {Math.max(2, lands - 6), 0, 6}, {lands + 14, 30, 12}}) {
			own.at(when[0], () -> {
				tell(foot, new Vec3(0, 2.8 * 1.6 + when[1], 0), way, size, size, size, when[2]);
				tell(shin, new Vec3(0, (2.8 + 7.4) * 1.6 + when[1], 0), way, size, size, size, when[2]);
			});
		}
		own.lifetime(lands + 28).start();
	}

	/** The paint lifts off him in flakes. */
	private void blister() {
		for (int i = 0; i < 14; i++) {
			Vec3 spot = on(boss().getRandom().nextDouble() * 32 - 16, 16 + boss().getRandom().nextDouble() * 22, boss().getRandom().nextBoolean() ? 1.4 : -1.4);
			level().sendParticles(new DustParticleOptions(i % 3 == 0 ? PINK : GREY, 3.2f), spot.x, spot.y, spot.z, 26, 2.4, 2.4, 2.4, 0.02);
		}
		Acts.sound(level(), on(0, 26, 0), "block.lava.pop", 5, 0.5);
		Acts.sound(level(), on(0, 26, 0), "block.wood.break", 5, 0.5);
	}

	// what he takes

	@Override
	protected double damageTakenScale() {
		return does == Does.COMES ? 0 : does == Does.LIES ? 1.8 : 1;
	}

	@Override
	protected void struck(Strike strike) {
		ServerPlayer player = strike.player();
		long now = level().getGameTime();
		if (player == null) {
			strike.multiply(0.4);
			return;
		}
		if (edge(player.position())) {
			by = player.getUUID();
			if (now - knocked > 5) {
				knocked = now;
				Vec3 hit = boss().position().add(0, 2.4, 0);
				Acts.sound(level(), hit, "block.wood.break", 2, 0.6);
				level().sendParticles(new DustParticleOptions(GREY, 1.6f), hit.x, hit.y, hit.z, 14, 0.8, 1.4, 0.8, 0);
			}
			return;
		}
		strike.multiply(0);
		if (now - knocked > 5) {
			knocked = now;
			Acts.sound(level(), player.position(), "block.wood.hit", 2, 0.5);
			if (Acts.every(player, "crossing_only_paint", 4)) {
				Txt.actionBar(player, "&7That is only paint. &fStand in his shadow.");
			}
		}
	}

	/** He goes over sideways like the board he is. What he held up behind him goes on over the top. */
	@Override
	protected void onDefeat() {
		super.onDefeat();
		Scene own = Scene.at(level(), centre()).budget(SceneVfx.Kind.ESSENTIAL, 21);
		List<DisplayElement> all = new ArrayList<>();
		for (Elephant.Part part : Elephant.PARTS) {
			all.add(own.add(Displays.viewRange(Displays.skyLit(Displays.item(ProcessionSight.stack(part.model, part.dyed() ? CLOTH : 0xFFFFFF), Xf.identity().scale(0.001f))), 8)));
		}
		Elephant.Pin[] pins = Elephant.pose(steps, 0);
		// To the south, where there is nothing but air behind him.
		double side = Math.cos(heading) >= 0 ? 1 : -1;
		own.every(2, () -> {
			double u = Math.clamp((own.age() - 6) / 44.0, 0, 1), roll = Math.PI / 2 * u * u * side, sinks = Math.max(0, own.age() - 240) * 0.03;
			Quaternionf way = Elephant.stands(heading, 0).rotateX((float) roll);
			float size = (float) (Elephant.SIZE * SIZE);
			for (int i = 0; i < pins.length; i++) {
				double h = pins[i].h() * SIZE, b = pins[i].b() * SIZE;
				Vec3 spot = at.add(Elephant.place(heading, 0, pins[i].a() * SIZE, h * Math.cos(roll) - b * Math.sin(roll) + Math.sin(Math.abs(roll)) * 2.4 - sinks, b * Math.cos(roll) + h * Math.sin(roll)));
				tell(all.get(i), spot, new Quaternionf(way).rotateZ((float) pins[i].turn()), size, size, size, own.age() < 2 ? 0 : 3);
			}
		});
		own.at(50, () -> {
			for (int i = -1; i <= 1; i++) {
				Vec3 spot = world(at).add(Elephant.place(heading, 0, i * 24, 0.5, side * 34));
				level().sendParticles(FLAKES, spot.x, spot.y, spot.z, 160, 9, 1, 9, 0.5);
				level().sendParticles(ParticleTypes.CLOUD, spot.x, spot.y + 1, spot.z, 30, 8, 1, 8, 0.1);
			}
			Acts.sound(level(), centre(), "entity.generic.explode", 6, 0.5);
			Acts.sound(level(), centre(), "block.bell.use", 6, 0.5);
			Acts.sound(level(), centre(), "block.wood.break", 6, 0.5);
		});
		own.lifetime(400).start();
		Procession column = Procession.of(level());
		if (column != null) {
			column.open(25 * 60 * 20);
			for (ServerPlayer player : level().players()) {
				Txt.send(player, "&6Nothing holds the column up any more. &7For the first time it goes on past the last turn, and there is an inn up there.");
			}
		}
	}
}
