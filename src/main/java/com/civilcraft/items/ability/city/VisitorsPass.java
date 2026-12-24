package com.civilcraft.items.ability.city;

import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Vfx;
import java.util.Optional;
import java.util.function.Predicate;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Visitor's Pass: a padlock that brings its own cell. The creature it hits can do nothing in there and can still be hit. */
final class VisitorsPass extends Act {
	static final int STAY = 100;
	static final int BOSS = 20;
	private static final double SPEED = 1.5;
	private static final double FAR = 26;
	private static final double DROP = 0.018;
	private static final double AIM = 0.35;
	/** Nothing wider than this fits into a cell. */
	private static final double WIDEST = 6;
	private static final float SIZE = 0.7f;
	private static final int BRASS = 0xE8B64C;
	/** After a throw that hits nothing the wait is short. */
	private static final double MISSED = 4;

	private final AbilityUse use;
	private final Thrown lock;
	private Vec3 speed;
	private double flown;
	private @Nullable Cell cell;
	private int since;
	private boolean homing;

	private VisitorsPass(AbilityUse use) {
		super(use.player());
		this.use = use;
		Vec3 look = owner.getLookAngle();
		speed = look.scale(SPEED);
		Vec3 from = owner.getEyePosition().add(look.scale(0.6)).add(0, -0.2, 0);
		lock = new Thrown(owner, use.stack(), City.PASS, from, xf -> xf.scale(0.3f), BRASS);
		Sfx.play(level, from, SoundEvents.TRIDENT_THROW.value(), 0.7f, 1.4f);
		Sfx.play(level, from, City.sound("block.chain.hit"), 0.8f, 1.4f);
	}

	static void init() {
		ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> !isGuest(source.getEntity()));
		DamageEvents.BEFORE_HIT.register(strike -> {
			if (isGuest(strike.attacker())) {
				strike.multiply(0);
			}
		});
	}

	static boolean toss(AbilityUse use) {
		if (Act.of(use.player(), VisitorsPass.class) != null) {
			return false;
		}
		new VisitorsPass(use).begin();
		return true;
	}

	/** Whether somebody sits in a cell right now. */
	private static boolean isGuest(@Nullable Entity entity) {
		if (entity == null || entity instanceof Player) {
			return false;
		}
		for (VisitorsPass act : Act.all(VisitorsPass.class)) {
			if (act.cell != null && act.cell.guest == entity) {
				return true;
			}
		}
		return false;
	}

	@Override
	protected boolean step(int age) {
		if (homing) {
			return !lock.comesHome(SIZE);
		}
		if (cell == null) {
			fly(age);
			return true;
		}
		int inside = age - since, stay = City.isBoss(cell.guest) ? BOSS : STAY;
		if (inside >= stay || !cell.holds()) {
			cell.open(false);
			cell = null;
			homing = true;
			return true;
		}
		cell.keep(inside, stay - inside);
		hang(inside);
		return true;
	}

	/** One tick through the air: against a wall, into a creature or on. */
	private void fly(int age) {
		Vec3 from = lock.at();
		speed = speed.add(0, -DROP, 0);
		Vec3 to = from.add(speed);
		HitResult wall = level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, owner));
		boolean stops = wall.getType() != HitResult.Type.MISS;
		if (stops) {
			to = wall.getLocation();
		}
		LivingEntity guest = first(from, to);
		if (guest != null) {
			if (guest.getBbWidth() > WIDEST) {
				City.refuse(owner, "It does not fit into a cell.");
				miss(guest.getBoundingBox().getCenter());
				return;
			}
			cell = new Cell(guest, owner.position());
			since = age;
			Fx.impact(level, guest.getBoundingBox().getCenter(), 0.5, Cell.GLASS);
			return;
		}
		flown += to.distanceTo(from);
		if (stops || flown >= FAR || !level.isLoaded(BlockPos.containing(to))) {
			miss(to.subtract(speed.normalize().scale(0.2)));
			return;
		}
		float spin = age * 40;
		float yaw = (float) Math.toDegrees(Math.atan2(speed.x, speed.z));
		lock.to(to, xf -> xf.rotY(yaw).rotX(spin).scale(SIZE), 1);
		level.sendParticles(ParticleTypes.WAX_ON, to.x, to.y, to.z, 1, 0.05, 0.05, 0.05, 1);
	}

	private @Nullable LivingEntity first(Vec3 from, Vec3 to) {
		Predicate<LivingEntity> enemies = Gear.enemies(owner);
		LivingEntity best = null;
		double near = Double.MAX_VALUE;
		for (LivingEntity entity : level.getEntitiesOfClass(LivingEntity.class, new AABB(from, to).inflate(AIM + 0.5))) {
			if (entity instanceof Player || isGuest(entity) || !enemies.test(entity)) {
				continue;
			}
			AABB box = entity.getBoundingBox().inflate(AIM);
			Optional<Vec3> hit = box.contains(from) ? Optional.of(from) : box.clip(from, to);
			if (hit.isPresent() && hit.get().distanceToSqr(from) < near) {
				near = hit.get().distanceToSqr(from);
				best = entity;
			}
		}
		return best;
	}

	private void miss(Vec3 at) {
		Vfx.puff(level, at, 0.4, BRASS);
		Sfx.play(level, at, City.sound("block.chain.break"), 1f, 1.3f);
		Abilities.capCooldown(owner, use.stack(), use.item(), use.ability(), MISSED);
		homing = true;
	}

	/** The lock on the door of the cell. */
	private void hang(int inside) {
		if (cell == null) {
			return;
		}
		Vec3 seam = cell.seam();
		float yaw = cell.yaw();
		if (inside == 1) {
			lock.to(seam, xf -> xf.rotY(yaw).rotZ(-40).scale(SIZE), 4);
		} else if (inside == 5) {
			lock.to(seam, xf -> xf.rotY(yaw).rotZ(12).scale(SIZE * 1.25f), 2);
			Sfx.play(level, seam, SoundEvents.IRON_TRAPDOOR_CLOSE, 0.8f, 1.8f);
		} else if (inside == 7) {
			lock.to(seam, xf -> xf.rotY(yaw).scale(SIZE), 3);
		}
	}

	@Override
	protected void end(boolean cut) {
		if (cell != null) {
			cell.open(cut);
			cell = null;
		}
		lock.back();
	}
}
