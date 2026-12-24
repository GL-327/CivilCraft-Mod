package com.civilcraft.items.ability.finds;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.vfx.Viewers;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Range Card: with it in the other hand a drawn bow shows its owner the way the arrow will go and where it comes down. */
final class RangeCard {
	private static final int PERIOD = 2;
	private static final double BOW = 3;
	private static final double CROSSBOW = 3.15;
	private static final double FALLS = 0.05;
	private static final double SLOWS = 0.99;
	private static final int LONGEST = 100;
	/** Dots right before the eye would only be in the way. */
	private static final int SKIPS = 2;
	private static final int PALE = 0xFFF2B0;
	private static final int RED = 0xFF5038;

	/** Where an arrow goes, one point for every tick, and what it meets at the end, if anything. */
	record Path(List<Vec3> points, @Nullable Vec3 lands, @Nullable LivingEntity meets) {
	}

	private RangeCard() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(PERIOD, () -> server.getPlayerList().getPlayers().forEach(RangeCard::look)));
	}

	private static void look(ServerPlayer player) {
		if (!Finds.CARD.equals(CustomItems.idOf(player.getOffhandItem()))) {
			return;
		}
		double speed = speed(player);
		if (speed > 0) {
			draw(player, path(player, player.getLookAngle().scale(speed)));
		}
	}

	/** How fast an arrow would leave right now, or 0 when nothing is drawn. */
	static double speed(ServerPlayer player) {
		ItemStack held = player.getMainHandItem();
		if (held.getItem() instanceof CrossbowItem) {
			return CrossbowItem.isCharged(held) ? CROSSBOW : 0;
		}
		if (!(held.getItem() instanceof BowItem) || !player.isUsingItem() || player.getUseItem() != held) {
			return 0;
		}
		float drawn = BowItem.getPowerForTime(player.getTicksUsingItem());
		return drawn < 0.1f ? 0 : drawn * BOW;
	}

	static Path path(ServerPlayer player, Vec3 speed) {
		ServerLevel level = player.level();
		Vec3 at = player.getEyePosition().subtract(0, 0.1, 0);
		List<Vec3> points = new ArrayList<>();
		for (int tick = 0; tick < LONGEST; tick++) {
			points.add(at);
			Vec3 to = at.add(speed);
			BlockHitResult wall = level.clip(new ClipContext(at, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
			Vec3 end = wall.getType() == HitResult.Type.MISS ? to : wall.getLocation();
			LivingEntity met = null;
			double nearest = Double.MAX_VALUE;
			for (LivingEntity body : level.getEntitiesOfClass(LivingEntity.class, new AABB(at, end).inflate(1), other -> other != player && other.isAlive() && other.isPickable())) {
				var touch = body.getBoundingBox().inflate(0.3).clip(at, end);
				if (touch.isPresent() && touch.get().distanceToSqr(at) < nearest) {
					met = body;
					nearest = touch.get().distanceToSqr(at);
				}
			}
			if (met != null) {
				return new Path(points, met.position().add(0, met.getBbHeight() / 2, 0), met);
			}
			if (wall.getType() != HitResult.Type.MISS) {
				return new Path(points, wall.getLocation(), null);
			}
			at = to;
			speed = speed.scale(SLOWS).subtract(0, FALLS, 0);
			if (at.y < level.getMinY() - 16) {
				break;
			}
		}
		return new Path(points, null, null);
	}

	private static void draw(ServerPlayer player, Path path) {
		ServerLevel level = player.level();
		ParticleOptions dot = Viewers.dust(PALE, 0.7f), mark = Viewers.dust(path.meets == null ? PALE : RED, 1.3f);
		for (int i = SKIPS; i < path.points.size(); i++) {
			dot(level, player, dot, path.points.get(i));
		}
		if (path.lands == null) {
			return;
		}
		double wide = path.meets == null ? 0.35 : path.meets.getBbWidth() * 0.6 + 0.2;
		for (int i = 0; i < 10; i++) {
			double turn = Math.PI * 2 * i / 10;
			dot(level, player, mark, path.lands.add(Math.cos(turn) * wide, 0.06, Math.sin(turn) * wide));
		}
		long far = Math.round(path.lands.distanceTo(player.getEyePosition()));
		City.tell(player, path.meets == null ? "&f" + far + " &7blocks" : "&c" + (path.meets instanceof Player who ? who.getPlainTextName() : Mobs.plainName(path.meets)) + " &7at &f" + far + " &7blocks");
	}

	private static void dot(ServerLevel level, ServerPlayer player, ParticleOptions dust, Vec3 at) {
		level.sendParticles(player, dust, true, true, at.x, at.y, at.z, 1, 0, 0, 0, 0);
	}
}
