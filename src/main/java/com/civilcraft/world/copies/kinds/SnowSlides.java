package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.piece.Chutes;
import com.civilcraft.world.copies.piece.CrossingLand;
import com.civilcraft.world.copies.piece.CrossingRoad;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The snow that comes down the gullies of E12. First it is heard, for five seconds and more, and a little of it runs down over the road. Then all
 * of it comes. It takes everything along that is on the road there but the elephants, who are too big to notice, and it puts whoever it has taken
 * down one ramp further below: cold, sore and alive. A roof of the road holds, and so does the far side of an elephant.
 */
final class SnowSlides {
	private static final Map<ServerLevel, SnowSlides> OF = new HashMap<>();
	/** Ticks from the first sound to the first snow on the road at the least, and how many blocks it comes in a tick once it is under way. */
	static final int WARNS = 96;
	private static final double QUICK = 1.75;
	/** How far from somebody one may begin and how many seconds there are between two of them, about. */
	private static final double NEAR = 130;
	private static final int REST = 24;
	private static final ParticleOptions SNOW = new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState());

	private static final class Slide {
		final Chutes.Chute chute;
		final int waits;
		final List<DisplayElement> lumps = new ArrayList<>();
		final Map<UUID, Double> taken = new HashMap<>();
		Scene scene;
		int age;

		Slide(Chutes.Chute chute) {
			this.chute = chute;
			// The higher it begins the longer it needs, so the sound of it always has the same start.
			this.waits = (int) Math.max(30, WARNS - chute.enters() / QUICK);
		}

		/** How far down its line the front of it is. */
		double front() {
			double t = age - waits;
			return t < 0 ? -1 : t < 16 ? QUICK * t * t / 32 : QUICK * (t - 8);
		}
	}

	private final ServerLevel level;
	private final CrossingLand land;
	private final List<Slide> slides = new ArrayList<>();
	private final Map<Chutes.Chute, Long> rested = new HashMap<>();
	private long until, next;

	private SnowSlides(ServerLevel level, CrossingLand land) {
		this.level = level;
		this.land = land;
		this.next = level.getGameTime() + 20 * 12;
	}

	static void hook() {
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			for (SnowSlides each : List.copyOf(OF.values())) {
				if (each.level.getGameTime() > each.until) {
					OF.remove(each.level);
					each.slides.forEach(slide -> slide.scene.stop());
				} else {
					each.tick();
				}
			}
		});
	}

	static void forget() {
		OF.clear();
	}

	/** Called once a second for each person in the copy. */
	static void wake(ServerLevel level, CrossingLand land) {
		SnowSlides now = OF.get(level);
		if (now == null || now.land != land) {
			now = new SnowSlides(level, land);
			OF.put(level, now);
		}
		now.until = level.getGameTime() + 45;
	}

	static SnowSlides of(ServerLevel level) {
		return OF.get(level);
	}

	/** Lets one come down now, for tests and for looking at it. */
	void start(Chutes.Chute chute) {
		Slide slide = new Slide(chute);
		Vec3 road = world(chute.road());
		slide.scene = Scene.at(level, road).budget(SceneVfx.Kind.COSMETIC, 15).javaOnly();
		RandomSource random = level.getRandom();
		for (int i = 0; i < 15; i++) {
			slide.lumps.add(slide.scene.add(Displays.viewRange(Displays.block(random.nextInt(5) == 0 ? Blk.of("packed_ice") : Blk.of("snow_block"), Xf.identity().scale(0.001f)), 5)));
		}
		slide.scene.start();
		slides.add(slide);
		rested.put(chute, level.getGameTime() + 20 * 60);
	}

	List<Slide> slides() {
		return slides;
	}

	/** Whether any snow is on its way. */
	boolean busy() {
		return !slides.isEmpty();
	}

	private Vec3 world(Vec3 local) {
		return local.add(land.x, 0, land.z);
	}

	private void tick() {
		long now = level.getGameTime();
		if (now >= next) {
			next = now + 20 * (REST / 2 + level.getRandom().nextInt(REST));
			choose(now);
		}
		slides.removeIf(slide -> {
			slide.age++;
			run(slide);
			boolean over = slide.front() > slide.chute.length() + 40;
			if (over) {
				slide.scene.stop();
			}
			return over;
		});
	}

	private void choose(long now) {
		// Never two in one gully, or the second would take whoever the first has only just put down.
		List<Chutes.Chute> near = Chutes.all().stream().filter(chute -> rested.getOrDefault(chute, 0L) < now && slides.stream().noneMatch(slide -> slide.chute.gully() == chute.gully()) && level.players().stream().anyMatch(player -> player.position().distanceToSqr(world(chute.road())) < NEAR * NEAR)).toList();
		if (!near.isEmpty() && slides.size() < 2) {
			start(near.get(level.getRandom().nextInt(near.size())));
		}
	}

	private void run(Slide slide) {
		Chutes.Chute chute = slide.chute;
		RandomSource random = level.getRandom();
		double front = slide.front();
		Vec3 road = world(chute.road()), top = world(chute.at(0));
		if (slide.age % 8 == 1 && front < chute.leaves()) {
			// It is heard before anything is to be seen of it, and louder every time.
			float loud = (float) Math.min(6, 1.5 + slide.age / 22.0);
			Vec3 from = front < 0 ? top : world(chute.at(front));
			Acts.sound(level, from, "entity.warden.heartbeat", loud, 0.5);
			Acts.sound(level, from, "block.powder_snow.break", loud, 0.5);
			if (slide.age % 24 == 1) {
				Acts.sound(level, from, "entity.lightning_bolt.thunder", Math.min(1.6, loud * 0.3), 0.5);
			}
		}
		if (front < chute.enters() && slide.age % 3 == 0) {
			// The first of it runs down over the road by itself.
			Vec3 at = world(chute.at(random.nextDouble() * chute.enters()));
			level.sendParticles(SNOW, at.x, at.y, at.z, 6, 1.4, 1, 0.6, 0.05);
			level.sendParticles(SNOW, road.x + random.nextGaussian() * 4, road.y + 1.5, chute.at(chute.enters()).z + land.z + 1.5, 8, 2.5, 0.8, 0.8, 0.05);
		}
		if (slide.age % 10 == 1 && front < chute.enters()) {
			for (ServerPlayer player : level.players()) {
				if (!player.isSpectator() && Math.abs(player.getX() - road.x) < 26 && Math.abs(player.getZ() - road.z) < 16 && Math.abs(player.getY() - road.y) < 7) {
					Txt.actionBar(player, safe(player, chute) ? "&bIt is coming down. &7You are out of its way." : Math.abs(player.getX() - road.x) < Chutes.WIDE + 3 ? "&b&lThe snow over you is moving. &fGet away from the gully." : "&bThe snow in the gully is moving. &7Stay where you are.");
				}
			}
		}
		if (front < 0) {
			return;
		}
		draw(slide, front);
		if (front > chute.enters() - 2 && front < chute.leaves() + 26) {
			take(slide);
		}
		carry(slide, front);
	}

	/** The big lumps tumble down the line one after another, and the air is white with the rest of it. */
	private void draw(Slide slide, double front) {
		Chutes.Chute chute = slide.chute;
		Vec3 road = world(chute.road());
		if (slide.age % 2 == 0) {
			for (int i = 0; i < slide.lumps.size(); i++) {
				double far = front - i * 2.1 + 3.5;
				Vec3 on = chute.at(far), at = world(on).subtract(road);
				double aside = Math.sin(i * 2.4) * (4.5 + i % 3), hop = Math.abs(Math.sin((slide.age + i * 7) * 0.33)) * 1.7;
				float size = far < 0 || far > chute.length() ? 0.001f : 1.7f + i * 5 % 7 * 0.45f;
				slide.scene.tween(slide.lumps.get(i), Xf.at(at.x + aside, at.y + hop, at.z).rotY(i * 40).rotX((slide.age * 17f + i * 50) % 360).scale(size).centered(), far < 2 ? 0 : 3);
			}
		}
		for (int i = 0; i < 5; i++) {
			double far = front - level.getRandom().nextDouble() * 26;
			if (far > 0 && far < chute.length()) {
				Vec3 at = world(chute.at(far));
				level.sendParticles(SNOW, at.x, at.y + 0.6, at.z, 16, 4.2, 1.2, 1.2, 0.2);
				level.sendParticles(ParticleTypes.CLOUD, at.x, at.y + 1.6, at.z, 3, 4, 1.4, 1.4, 0.05);
			}
		}
		if (slide.age % 6 == 0 && front < chute.length()) {
			Acts.sound(level, world(chute.at(front)), "entity.generic.explode", 2.2, 0.5);
			Acts.sound(level, world(chute.at(front)), "block.snow.break", 4, 0.5);
		}
	}

	/** A roof over the head, a castle underfoot or an elephant in between. */
	private boolean safe(ServerPlayer player, Chutes.Chute chute) {
		Procession column = Procession.of(level);
		if (player.isSpectator() || player.isPassenger() || player.getAbilities().flying || land.works.sheltered(player.getX() - land.x, player.getY(), player.getZ() - land.z)) {
			return true;
		}
		if (column == null) {
			return false;
		}
		double inner = Math.signum(chute.at(chute.enters()).z - chute.road().z), z = (player.getZ() - land.z - chute.road().z) * inner;
		for (int i = 0; i < Procession.COUNT; i++) {
			Procession.Place p = column.now(i);
			if (p.whole() > 0.9 && Math.abs(p.at().x - player.getX()) < 17 && Math.abs(p.at().y - player.getY()) < 6 && z < (p.at().z - land.z - chute.road().z) * inner - 1) {
				return true;
			}
		}
		return false;
	}

	private void take(Slide slide) {
		Vec3 road = world(slide.chute.road());
		for (ServerPlayer player : level.players()) {
			if (!slide.taken.containsKey(player.getUUID()) && player.isAlive() && slide.chute.meets(player.getX() - land.x, player.getY(), player.getZ() - land.z) && !safe(player, slide.chute)) {
				slide.taken.put(player.getUUID(), Math.max(slide.front() - 3, slide.chute.enters()));
				if (!player.isCreative()) {
					// It never kills anybody. The cold and the way back up are enough.
					Damage.deal(player, null, Hit.trueDamage(Math.max(0, Math.min(Vitals.maxHp(player) * 0.12, Vitals.hp(player) - 2))).knockback(0));
					player.setTicksFrozen(Math.max(player.getTicksFrozen(), 120));
				}
				Acts.effect(player, MobEffects.SLOW_FALLING, 5, 1);
				Acts.sound(level, player.position(), "block.powder_snow.fall", 2, 0.5);
				Txt.actionBar(player, "&bIt has you.");
			}
		}
		for (Mob mob : level.getEntitiesOfClass(Mob.class, new AABB(road.x - Chutes.WIDE, road.y - 2, road.z - CrossingRoad.HALF, road.x + Chutes.WIDE, road.y + 5, road.z + CrossingRoad.HALF), Mob::isAlive)) {
			if (!mob.isNoAi() && !mob.isInvulnerable() && !land.works.sheltered(mob.getX() - land.x, mob.getY(), mob.getZ() - land.z)) {
				mob.setDeltaMovement(0, 0.3, 1.1);
				mob.needsSync = true;
			}
		}
	}

	/** Takes whoever it has along with it, a step off the rock, and lets go of them where it comes to rest. */
	private void carry(Slide slide, double front) {
		Chutes.Chute chute = slide.chute;
		for (Map.Entry<UUID, Double> each : List.copyOf(slide.taken.entrySet())) {
			ServerPlayer player = (ServerPlayer) level.getPlayerByUUID(each.getKey());
			double far = each.getValue();
			if (player == null || !player.isAlive() || far < 0) {
				continue;
			}
			far += QUICK * 0.8;
			boolean there = far > chute.length() - 6;
			slide.taken.put(each.getKey(), there ? -1 : far);
			Vec3 to = world(chute.at(far)).add(0, 1.4, far > chute.leaves() ? 2.4 : 0), way = to.subtract(player.position());
			if (way.lengthSqr() > 14 * 14) {
				// Something else has them.
				slide.taken.put(each.getKey(), -1.0);
				continue;
			}
			Vec3 pull = way.scale(there ? 0.2 : 0.55);
			player.setDeltaMovement(pull.length() > 2.2 ? pull.normalize().scale(2.2) : pull);
			player.connection.send(new ClientboundSetEntityMotionPacket(player));
			player.resetFallDistance();
			level.sendParticles(player, SNOW, false, false, player.getX(), player.getY() + 1, player.getZ(), 12, 0.6, 0.7, 0.6, 0.1);
			if (there) {
				Chutes.all().stream().filter(other -> other.gully() == chute.gully() && other.ramp() == chute.ramp() - 1).forEach(other -> rested.merge(other, level.getGameTime() + 20 * 45, Math::max));
				Txt.actionBar(player, chute.ramp() > 0 ? "&7It has put you down one ramp further below." : "&7It has put you down by the lake.");
				Acts.effect(player, MobEffects.SLOW_FALLING, 3, 1);
			}
		}
	}

	/** Whether the ground under a place is loaded, for a test. */
	boolean stands(Chutes.Chute chute) {
		return level.isLoaded(BlockPos.containing(world(chute.road())));
	}
}
