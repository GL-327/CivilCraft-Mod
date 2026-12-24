package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.mobs.MobTiers;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.TrailParticleOption;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.phys.Vec3;

/**
 * The keeper of F12: the one gust, gathered. There is nobody in it. What there is to see is the sand it carries, and that has the shape of
 * something with wings that stands and leans on the air. It blows the way it faces, so whoever wants to get at it walks uphill all the way,
 * and it can only be struck from in front by somebody who is going into it. Every so often it takes a breath and everybody goes back to the
 * far side of the beach. A screen of cloth to stand behind keeps the worst of it off.
 */
final class Headwind extends CopyBoss {
	private static final int SAND = 0xD2CCBE, PALE = 0xF2EEE4, GREY = 0x8E939C;
	/** How far from the middle it stands, how high its middle is and how long the longest barb of a wing. */
	private static final double OUT = 21, HIGH = 3.6, WING = 6.6;
	/** What it is made of: barbs to each wing, turns of sand round its body and the two over its head. */
	private static final int BARBS = 8, TURNS = 5;
	/** How far to each side of where it looks somebody is still in front of it. */
	private static final double FRONT = Math.cos(Math.toRadians(68));

	private enum Does { COMES, BLOWS, LULLS, CROSSES }

	private final MobType moult;
	private Does does = Does.COMES;
	private int since, harder;
	/** Where it is from the middle of the floor and which way it blows. */
	private Vec3 at = new Vec3(46, 60, -10), from = at, to = new Vec3(0, 0, OUT), faces = new Vec3(0, 0, -1);
	/** Where on its round it stands, counted from the south, and where it wants to be. */
	private double stands, wants;
	private double blow = 1, gathered = 1;
	private final Set<UUID> met = new HashSet<>();
	private Scene scene;
	private final List<ItemDisplayElement> barbs = new ArrayList<>(), turns = new ArrayList<>();
	private ItemDisplayElement shadow;
	private long rang;

	Headwind(Copy copy, MobType body, MobType moult, ServerLevel level, Vec3 centre, int participants) {
		super(copy, body, level, centre, participants, rare("flight_trim_tab", 0.06), rare("flight_ground_peg", 0.06));
		this.moult = moult;
		emerge(0);
		selfMoving();
		move(gale(), 1.7, 11);
		move(sandblast(), 1.35, 8);
		move(lull(), 0.9, 26);
		move(updraught(), 1.4, 13);
		move(crosses().fromPhase(2), 1.7, 19);
		move(spindrift().fromPhase(2), 1.5, 15);
		phase(0.66, () -> {
			say("&fIt has found out that it can turn.");
			harder = 1;
			gather(2);
		});
		phase(0.3, () -> {
			say("&fIt has never been this small, and it has never blown this hard.");
			harder = 2;
			gather(3);
		});
	}

	static void hook() {
		DamageEvents.BEFORE_HIT.register(strike -> {
			if (BossFight.of(strike.victim()) instanceof Headwind wind && strike.kind() != Hit.Kind.TRUE && strike.kind() != Hit.Kind.ENVIRONMENT) {
				Entity who = strike.attacker();
				if (who instanceof ServerPlayer player && !wind.meets(player)) {
					strike.multiply(0);
					wind.through(player);
				}
			}
		});
	}

	// what gets at it

	/** Whether somebody is in front of it and on the way into it. */
	private boolean meets(ServerPlayer player) {
		if (does == Does.CROSSES || does == Does.COMES) {
			return false;
		}
		Vec3 off = player.position().subtract(world(at)).multiply(1, 0, 1);
		if (off.lengthSqr() > 1 && off.normalize().dot(faces) < FRONT) {
			return false;
		}
		Input keys = player.getLastClientInput();
		Vec3 went = player.getKnownMovement().multiply(1, 0, 1);
		return keys.forward() && player.getLookAngle().multiply(1, 0, 1).normalize().dot(faces) < -0.2 || went.dot(faces) < -0.04 || does == Does.LULLS;
	}

	/** The blow went through sand and nothing. */
	private void through(ServerPlayer player) {
		long now = level().getGameTime();
		if (now - rang > 12) {
			rang = now;
			Acts.sound(level(), world(at).add(0, HIGH, 0), "block.sand.hit", 1.6, 0.6);
			Txt.actionBar(player, "&7It goes through. &fOnly from in front, and only walking into it.");
		}
	}

	@Override
	protected double damageTakenScale() {
		// Half of the time nobody can get at it, so the other half counts for more.
		return does == Does.LULLS ? 2.3 : 1.7;
	}

	// where it is

	private Vec3 world(Vec3 local) {
		return centre().add(local);
	}

	private Vec3 post(double turn) {
		return new Vec3(Math.sin(turn) * OUT, 0, Math.cos(turn) * OUT);
	}

	@Override
	protected void dress() {
		hideBody(boss());
		boss().setNoAi(true);
		boss().setNoGravity(true);
		scene = Scene.at(level(), centre()).budget(SceneVfx.Kind.ESSENTIAL, 2 * BARBS + TURNS + 1);
		for (int i = 0; i < 2 * BARBS; i++) {
			barbs.add(scene.add(Displays.viewRange(Displays.skyLit(Displays.item(FlightSight.stack("streak", i % 3 == 0 ? PALE : SAND), Xf.identity().scale(0.001f))), 4)));
		}
		for (int i = 0; i < TURNS; i++) {
			turns.add(scene.add(Displays.viewRange(Displays.skyLit(Displays.item(FlightSight.stack("whorl", i % 2 == 0 ? PALE : SAND), Xf.identity().scale(0.001f))), 4)));
		}
		shadow = scene.add(Displays.skyLit(Displays.item(Fx.stack("floor_disc_fill", 0x2A3038), Xf.identity().scale(0.001f))));
		scene.start();
		Scene own = scene;
		onCleanup(own::stop);
		say("&fSomething is coming down over the dune, and it is only air.");
		Acts.sound(level(), centre().add(20, 20, 0), "entity.breeze.inhale", 5, 0.5);
		Acts.sound(level(), centre().add(20, 20, 0), "entity.breeze.slide", 5, 0.5);
	}

	@Override
	protected void tickBody() {
		since++;
		double want = 1, open = 1;
		switch (does) {
			case COMES -> {
				double u = Math.min(1, since / 70.0), eased = u * u * (3 - 2 * u);
				at = from.lerp(to, eased).add(0, Math.sin(Math.PI * eased) * 6, 0);
				want = 0.4;
				if (since >= 70) {
					go(Does.BLOWS);
				}
			}
			case BLOWS -> {
				// It keeps to the windward side and goes to and fro there after whoever is nearest.
				ServerPlayer near = present().stream().min(java.util.Comparator.comparingDouble(player -> player.position().distanceToSqr(world(at)))).orElse(null);
				if (near != null && since % 40 == 0) {
					double side = Math.asin(Math.clamp((near.getX() - centre().x) * 0.8 / OUT, -0.62, 0.62));
					wants = Math.cos(wants) > 0 ? side : Math.PI - side;
				}
				stands += Math.clamp(wrap(wants - stands), -0.011, 0.011);
				at = post(stands).add(0, 0.35 * Math.sin(since * 0.07), 0);
				turnTo(near == null ? Vec3.ZERO : near.position().subtract(centre()), 1.5 + harder * 0.4);
			}
			case LULLS -> {
				want = 0;
				open = since < 90 ? 0.45 : 0.45 + (since - 90) / 20.0 * 1.1;
				at = at.multiply(1, 0, 1).add(0, -0.6 * Math.min(1, since / 20.0), 0);
				if (since >= 112) {
					go(Does.BLOWS);
				}
			}
			case CROSSES -> {
				double u = Math.clamp((since - 34) / 26.0, 0, 1);
				open = 1.25;
				want = 0.7;
				if (since == 34) {
					met.clear();
					Acts.sound(level(), world(at), "item.trident.riptide_3", 3, 0.5);
				}
				Vec3 was = at;
				at = from.lerp(to, u * u * (3 - 2 * u)).add(0, 0.4, 0);
				run(was);
				if (since >= 62) {
					stands = Math.atan2(at.x, at.z);
					wants = stands;
					faces = at.multiply(-1, 0, -1).normalize();
					go(Does.BLOWS);
				}
			}
		}
		blow += Math.clamp(want - blow, -0.05, 0.03);
		gathered += (open - gathered) * 0.12;
		boss().teleportTo(world(at).x, world(at).y + 0.1, world(at).z);
		OneGust gust = OneGust.of(level());
		if (gust != null) {
			gust.lend(centre(), 46, faces, blow);
		}
		lean();
		place();
	}

	private static double wrap(double angle) {
		return Math.atan2(Math.sin(angle), Math.cos(angle));
	}

	private void go(Does what) {
		does = what;
		since = 0;
	}

	private void turnTo(Vec3 spot, double most) {
		Vec3 way = spot.subtract(at).multiply(1, 0, 1);
		if (way.lengthSqr() < 1) {
			return;
		}
		double is = Math.atan2(faces.x, faces.z), be = Math.atan2(way.x, way.z), next = is + Math.clamp(wrap(be - is), -Math.toRadians(most), Math.toRadians(most));
		faces = new Vec3(Math.sin(next), 0, Math.cos(next));
	}

	/** Whoever stands on the ground in front of it is pressed back a little all the time. */
	private void lean() {
		if (since % 2 != 0 || blow < 0.3) {
			return;
		}
		for (ServerPlayer player : present()) {
			if (player.onGround() && !player.isShiftKeyDown() && !sheltered(player)) {
				double near = Math.clamp(1.25 - player.position().distanceTo(world(at)) / 40, 0.4, 1);
				if (!Viewers.bedrock(player)) {
					player.connection.send(new net.minecraft.network.protocol.game.ClientboundAddEntityMotionPacket(player.getId(), faces.scale(0.034 * blow * near)));
				}
			}
		}
	}

	/** Whether somebody has a screen between them and it. */
	private boolean sheltered(ServerPlayer player) {
		BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
		for (double d = 0.8; d < 6; d += 0.7) {
			pos.set(net.minecraft.util.Mth.floor(player.getX() - faces.x * d), net.minecraft.util.Mth.floor(player.getY() + 1.2), net.minecraft.util.Mth.floor(player.getZ() - faces.z * d));
			if (!level().getBlockState(pos).getCollisionShape(level(), pos).isEmpty()) {
				return true;
			}
		}
		return false;
	}

	// what there is to see

	/** The far end of a barb of a wing from its middle, with {@code side} -1 for its left and 1 for its right, and where it begins. */
	private Vec3[] barb(int side, int i, double time) {
		double u = i / (double) (BARBS - 1), up = Math.toRadians(74 - 104 * u + 7 * Math.sin(time * 0.11 + i * 0.7)), length = WING * (1 - 0.36 * Math.abs(u - 0.32)) * gathered;
		Vec3 right = new Vec3(-faces.z, 0, faces.x);
		Vec3 begins = right.scale(side * (0.7 + 0.25 * u)).add(0, HIGH + 1.5 - 1.7 * u, 0);
		// The ends are blown forward, the more the harder it blows.
		Vec3 ends = begins.add(right.scale(side * Math.cos(up) * length)).add(0, Math.sin(up) * length, 0).add(faces.scale((1.1 + 0.5 * Math.sin(time * 0.17 + i)) * blow));
		return new Vec3[] {begins, ends};
	}

	private void place() {
		if (scene == null || scene.isEnded()) {
			return;
		}
		int age = scene.age();
		if (age % 3 == 0) {
			int glide = age == 0 ? 0 : 3;
			for (int k = 0; k < 2 * BARBS; k++) {
				Vec3[] line = barb(k < BARBS ? -1 : 1, k % BARBS, age);
				Vec3 way = line[1].subtract(line[0]), middle = at.add(line[0].add(line[1]).scale(0.5));
				float wide = (float) (0.75 + 0.35 * gathered);
				scene.tween(barbs.get(k), Xf.at(middle).aim(way.x, way.y, way.z).rotZ(90).scale(wide, wide, (float) way.length()), glide);
			}
			for (int k = 0; k < TURNS; k++) {
				double h = 0.5 + k * 1.15 * (0.6 + 0.4 * gathered), size = (k == TURNS - 1 ? 1.5 : 1.7 + 0.5 * Math.sin(k * 1.4)) * (0.7 + 0.3 * gathered) * (does == Does.LULLS ? 1.5 : 1);
				scene.tween(turns.get(k), Xf.at(at.add(0, h, 0)).rotY((age * (13 + k) + k * 70) % 360).rotX((float) (7 * Math.sin(age * 0.09 + k))).scale((float) size, 1, (float) size), glide);
			}
			scene.tween(shadow, Xf.at(at.x, 0.06, at.z).rotX(90).scale((float) (5.5 * gathered)), glide);
		}
		if (age % 2 == 0) {
			stream(age);
		}
		if (age % 23 == 0 && blow > 0.3) {
			Acts.sound(level(), world(at), "entity.breeze.idle_air", 2.2, 0.5 + 0.1 * harder);
		}
	}

	/** Sand streams off it the way it blows. For those who see no displays it is all there is of it. */
	private void stream(int age) {
		boolean plain = !Viewers.bedrockNear(level(), world(at)).isEmpty() && age % 6 == 0;
		for (int i = 0; i < (int) (2 + 5 * blow); i++) {
			int k = level().getRandom().nextInt(2 * BARBS);
			Vec3[] line = barb(k < BARBS ? -1 : 1, k % BARBS, age);
			Vec3 a = world(at).add(line[0].lerp(line[1], level().getRandom().nextDouble())), b = a.add(faces.scale(7 + 12 * level().getRandom().nextDouble())).add(0, -1.5 * level().getRandom().nextDouble(), 0);
			for (ServerPlayer player : level().players()) {
				if (!Viewers.bedrock(player) && player.position().closerThan(a, 80)) {
					level().sendParticles(player, new TrailParticleOption(b, i % 3 == 0 ? PALE : SAND, 14), true, false, a.x, a.y, a.z, 1, 0.1, 0.1, 0.1, 0);
				}
			}
		}
		if (plain) {
			for (int k = 0; k < 2 * BARBS; k++) {
				Vec3[] line = barb(k < BARBS ? -1 : 1, k % BARBS, age);
				for (int i = 0; i < 5; i++) {
					Vec3 p = world(at).add(line[0].lerp(line[1], i / 4.0));
					Viewers.particle(level(), p, Viewers.dust(i % 2 == 0 ? PALE : SAND, 2.4f), 1, 0.05, 0.05, 0.05, 0);
				}
			}
			for (int h = 0; h < 5; h++) {
				Viewers.ring(level(), world(at).add(0, 0.6 + h, 0), 0.9, Viewers.dust(SAND, 2f), 6);
			}
		}
	}

	@Override
	protected void onDefeat() {
		super.onDefeat();
		OneGust gust = OneGust.of(level());
		if (gust != null) {
			gust.still(20 * 45);
		}
		Vec3 here = world(at);
		for (ServerPlayer player : level().players()) {
			Txt.send(player, "&fThe wind has dropped. &7You can hear the sea, and it is a good deal nearer than you thought. It will not last.");
		}
		Acts.sound(level(), here, "entity.breeze.death", 5, 0.5);
		// All it carried comes down at once.
		Scene last = Scene.at(level(), here).budget(SceneVfx.Kind.ESSENTIAL, 2 * BARBS);
		for (int k = 0; k < 2 * BARBS; k++) {
			Vec3[] line = barb(k < BARBS ? -1 : 1, k % BARBS, 0);
			Vec3 way = line[1].subtract(line[0]), middle = line[0].add(line[1]).scale(0.5);
			var bar = last.add(Displays.viewRange(Displays.skyLit(Displays.item(FlightSight.stack("streak", k % 3 == 0 ? PALE : SAND), Xf.at(middle).aim(way.x, way.y, way.z).rotZ(90).scale(1, 1, (float) way.length()))), 4));
			last.at(4 + k, () -> last.tween(bar, Xf.at(middle.x * 1.25, 0.1, middle.z * 1.25 + 0.01).aim(way.x, 0, way.z + 0.01).scale(1.4f, 1, (float) way.length()), 34));
			last.at(120, () -> last.tween(bar, Xf.at(middle.x * 1.25, -0.4, middle.z * 1.25).scale(0.001f), 30));
		}
		last.lifetime(156).start();
	}

	private void gather(int count) {
		for (Vec3 spot : round(centre(), count, 13, boss().getRandom().nextDouble() * 6)) {
			var mob = Mobs.spawn(moult, level(), spot.add(0, 3, 0), owner());
			Mobs.setLevel(mob, copy.mobLevel(), MobTiers.maxHp(moult.maxHp(), copy.mobLevel(), 1) / 4);
		}
	}

	// what it does

	private Vec3 flat(Vec3 spot) {
		return new Vec3(spot.x, centre().y, spot.z);
	}

	private void strike(ServerPlayer player, double percent) {
		Damage.deal(player, boss(), Hit.mob(damage(pct(percent))).knockback(0));
	}

	/** It takes a breath and lets go of all of it. Behind a screen there is nothing but noise. */
	private Move gale() {
		return Move.of("Gale", (fight, target, windup) -> {
			Vec3 way = faces;
			Telegraph mark = Telegraph.cone(level(), flat(world(at)), way, 116, 44, windup, PALE);
			fight.mark(mark, () -> {
				for (ServerPlayer player : present()) {
					Vec3 off = player.position().subtract(world(at)).multiply(1, 0, 1);
					if (off.lengthSqr() > 0.5 && off.normalize().dot(way) < Math.cos(Math.toRadians(58)) || player.getY() - centre().y > 24) {
						continue;
					}
					if (sheltered(player)) {
						Txt.actionBar(player, "&7The screen took it.");
						continue;
					}
					strike(player, 9);
					OneGust.toss(player, way.scale(1.55).add(0, 0.72, 0));
					Acts.sound(level(), player.position(), "entity.breeze.wind_burst", 2, 0.6);
				}
				Acts.sound(level(), world(at), "entity.breeze.jump", 4, 0.5);
				for (int i = 0; i < 40; i++) {
					double turn = Math.atan2(way.x, way.z) + (level().getRandom().nextDouble() - 0.5) * 1.9;
					Vec3 a = world(at).add(0, 0.5 + 5 * level().getRandom().nextDouble(), 0), b = a.add(Math.sin(turn) * 34, -0.5, Math.cos(turn) * 34);
					level().sendParticles(new TrailParticleOption(b, i % 3 == 0 ? PALE : SAND, 16), a.x, a.y, a.z, 1, 0.8, 0.5, 0.8, 0);
				}
			});
			Acts.sound(level(), world(at), "entity.breeze.inhale", 4, 0.5);
			say("&7It breathes in. &fGet behind something.");
		});
	}

	/** Sand in straight lines the way it blows, one through each person and more beside them. */
	private Move sandblast() {
		return Move.of("Sandblast", (fight, target, windup) -> {
			Vec3 way = faces, side = new Vec3(-way.z, 0, way.x);
			List<Vec3> through = new ArrayList<>(everyone());
			for (int i = 0; i < 2 + harder; i++) {
				through.add(target.position().add(side.scale((i % 2 == 0 ? 1 : -1) * (5.5 + 3.5 * i))));
			}
			for (int i = 0; i < Math.min(9, through.size()); i++) {
				Vec3 off = flat(through.get(i)).subtract(centre());
				Vec3 start = centre().add(side.scale(off.dot(side))).add(way.scale(-34)), stop = start.add(way.scale(68));
				Telegraph mark = Telegraph.line(level(), start, stop, 2.8, (int) windup + i % 3 * 6, SAND);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(11), 0.4, start);
					for (int k = 0; k < 12; k++) {
						Vec3 a = start.add(way.scale(5.6 * k)).add(0, 0.3 + 1.2 * level().getRandom().nextDouble(), 0);
						level().sendParticles(new TrailParticleOption(a.add(way.scale(9)), k % 2 == 0 ? PALE : GREY, 9), a.x, a.y, a.z, 3, 0.9 * Math.abs(side.x), 0.4, 0.9 * Math.abs(side.z), 0);
					}
					Acts.sound(level(), start.add(way.scale(34)), "block.sand.break", 3, 0.6);
				});
			}
			Acts.sound(level(), target.position(), "block.sand.fall", 3, 0.6);
		});
	}

	/** It drops. Everybody comes down, and for four seconds there is nothing to walk against. Then it is back all at once. */
	private Move lull() {
		return Move.of("Lull", (fight, target, windup) -> {
			if (does != Does.BLOWS) {
				return;
			}
			go(Does.LULLS);
			say("&fIt has dropped. &7Now, from any side.");
			Acts.sound(level(), world(at), "entity.breeze.land", 4, 0.5);
			after(88, () -> {
				if (does == Does.LULLS) {
					Telegraph ring = Telegraph.circle(level(), flat(world(at)), 9, 24, GREY);
					mark(ring, () -> {
						for (ServerPlayer player : hit(ring, pct(15), 0, flat(world(at)))) {
							Vec3 off = player.position().subtract(world(at)).multiply(1, 0, 1);
							OneGust.toss(player, (off.lengthSqr() < 0.1 ? faces : off.normalize()).scale(1.1).add(0, 0.6, 0));
						}
						Acts.sound(level(), world(at), "entity.breeze.wind_burst", 4, 0.5);
					});
				}
			});
		});
	}

	/** The air comes up under everybody and takes them along. It is quite soft up there, and a long way from it. */
	private Move updraught() {
		return Move.of("Updraught", (fight, target, windup) -> {
			List<Vec3> under = new ArrayList<>(everyone());
			for (Vec3 spot : round(centre(), 3 + harder, 9 + 7 * boss().getRandom().nextDouble(), boss().getRandom().nextDouble() * 6)) {
				under.add(spot);
			}
			for (Vec3 spot : under) {
				Telegraph mark = Telegraph.circle(level(), flat(spot), 3.1, windup, PALE);
				fight.mark(mark, () -> {
					for (ServerPlayer player : hit(mark, pct(8), 0, flat(spot))) {
						OneGust.toss(player, new Vec3(0, 1.15, 0));
					}
					for (int k = 0; k < 9; k++) {
						double a = k * Math.PI * 2 / 9;
						Vec3 foot = flat(spot).add(Math.cos(a) * 2.4, 0.1, Math.sin(a) * 2.4);
						level().sendParticles(new TrailParticleOption(foot.add(0, 13, 0), k % 2 == 0 ? PALE : SAND, 15), foot.x, foot.y, foot.z, 2, 0.2, 0.1, 0.2, 0);
					}
					Acts.sound(level(), spot, "entity.breeze.jump", 2, 0.7);
				});
			}
		});
	}

	/** It goes through the middle to the other side, and from then on it blows the other way. */
	private Move crosses() {
		return Move.of("Backs Round", (fight, target, windup) -> {
			if (does != Does.BLOWS) {
				return;
			}
			go(Does.CROSSES);
			from = at.multiply(1, 0, 1);
			Vec3 over = target.position().subtract(centre()).multiply(1, 0, 1), way = over.subtract(from).lengthSqr() < 4 ? from.scale(-1).normalize() : over.subtract(from).normalize();
			double b = from.dot(way);
			to = from.add(way.scale(-b + Math.sqrt(Math.max(1, b * b - from.lengthSqr() + OUT * OUT))));
			if (to.distanceTo(from) < 14) {
				to = from.scale(-1);
			}
			faces = to.subtract(from).normalize();
			Telegraph lane = Telegraph.line(level(), flat(world(from)), flat(world(to)), 7, 34, GREY);
			mark(lane, () -> { });
			say("&7It is coming through.");
			Acts.sound(level(), world(at), "entity.breeze.inhale", 4, 0.7);
		});
	}

	/** Whoever is in the way of it while it crosses. */
	private void run(Vec3 was) {
		Vec3 went = at.subtract(was).multiply(1, 0, 1);
		if (went.length() < 0.25) {
			return;
		}
		for (ServerPlayer player : present()) {
			Vec3 off = player.position().subtract(world(at)).multiply(1, 0, 1);
			if (off.length() < 3.6 && player.getY() - centre().y < 8 && met.add(player.getUUID())) {
				strike(player, 13);
				Vec3 side = off.subtract(went.normalize().scale(off.dot(went.normalize())));
				OneGust.toss(player, went.normalize().scale(0.8).add(side.lengthSqr() < 0.01 ? new Vec3(-went.z, 0, went.x).normalize() : side.normalize().scale(0.7)).add(0, 0.65, 0));
				Acts.sound(level(), player.position(), "entity.breeze.wind_burst", 2, 0.5);
			}
		}
	}

	/** Rings of sand that run out from the middle, one after the other, with room to stand between them. */
	private Move spindrift() {
		return Move.of("Spindrift", (fight, target, windup) -> {
			Vec3 middle = flat(target.position().lerp(centre(), 0.5));
			for (int i = 0; i < 3 + harder / 2; i++) {
				double inner = 2.5 + 6.4 * i, outer = inner + 3.7;
				Telegraph mark = Telegraph.ring(level(), middle, inner, outer, windup + i * 13, i % 2 == 0 ? PALE : GREY);
				fight.mark(mark, () -> {
					for (ServerPlayer player : hit(mark, pct(11), 0, middle)) {
						OneGust.toss(player, faces.scale(0.5).add(0, 0.6, 0));
					}
					int points = (int) (outer * 3.2);
					for (int k = 0; k < points; k++) {
						double a = k * Math.PI * 2 / points, r = (inner + outer) / 2;
						Vec3 p = middle.add(Math.cos(a) * r, 0.4, Math.sin(a) * r), q = middle.add(Math.cos(a + 0.5) * r, 0.9, Math.sin(a + 0.5) * r);
						level().sendParticles(new TrailParticleOption(q, k % 2 == 0 ? PALE : SAND, 12), p.x, p.y, p.z, 1, 0.3, 0.2, 0.3, 0);
					}
					Acts.sound(level(), middle, "entity.breeze.slide", 3, 0.7);
				});
			}
		});
	}
}
