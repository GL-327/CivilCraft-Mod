package com.civilcraft.items.ability.campus;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.finds.Finds;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Stethoscope: tells what is behind a wall. How thick it is, how large the next hollow is, how many hearts beat in it and whether there is a
 * lid, water or fire in there. It says nothing about ore, which makes no sound.
 */
final class Stethoscope {
	static final int DEEP = 24;
	private static final int REACH = 12;
	private static final int MOST = 1500;

	/** What there is behind a wall. {@code wall} is how many blocks are in the way, {@code room} how many are free behind them. */
	record Heard(int wall, int room, int hearts, boolean lid, boolean cage, boolean water, boolean lava) {
	}

	private Stethoscope() {
	}

	static boolean listen(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		BlockHitResult hit = Finds.aimed(player);
		if (hit == null) {
			return City.refuse(player, "Put it to a wall, a floor or a ceiling.");
		}
		if (!Protection.allow(player, Action.CONTAINER, hit.getBlockPos())) {
			return false;
		}
		Heard heard = through(level, hit.getBlockPos(), hit.getDirection().getOpposite());
		Vec3 at = hit.getLocation();
		level.sendParticles(ParticleTypes.SCULK_CHARGE_POP, at.x, at.y, at.z, 6, 0.1, 0.1, 0.1, 0.01);
		Sfx.playTo(player, City.sound("block.copper.hit"), 0.5f, 1.7f);
		for (int i = 0; i < Math.min(3, heard.hearts); i++) {
			Tasks.later(6 + i * 12, () -> Sfx.playTo(player, SoundEvents.WARDEN_HEARTBEAT, 1.4f, 1.1f));
		}
		Txt.send(player, words(heard));
		return true;
	}

	static String words(Heard heard) {
		if (heard.wall >= DEEP && heard.room == 0 && !heard.water && !heard.lava) {
			return "&7Nothing. It is solid for &f" + DEEP + " &7blocks and more.";
		}
		StringBuilder out = new StringBuilder("&f" + heard.wall + (heard.wall == 1 ? " &7block of wall" : " &7blocks of wall"));
		if (heard.room == 0) {
			return out.append(heard.lava ? " and then something &cthick and hot&7." : " and then &bwater&7.").toString();
		}
		out.append(" and then ").append(heard.room < 12 ? "a &fgap&7." : heard.room < 90 ? "a &fsmall space&7." : heard.room < 500 ? "a &froom&7." : heard.room < MOST ? "a &flarge space&7." : "&fmore space than you can hear the end of&7.");
		List<String> more = new ArrayList<>();
		if (heard.hearts > 0) {
			more.add("&c" + heard.hearts + (heard.hearts == 1 ? " heart beats" : " hearts beat") + " in there.");
		}
		if (heard.cage) {
			more.add("&cSomething turns round and round in a cage.");
		}
		if (heard.lid) {
			more.add("&6A lid creaks.");
		}
		if (heard.water) {
			more.add("&bWater runs.");
		}
		if (heard.lava) {
			more.add("&cIt bubbles.");
		}
		return more.isEmpty() ? out.append(" It is quiet in there.").toString() : out.append(' ').append(String.join(" ", more)).toString();
	}

	/** Goes in at a block, the way given, until something other than wall comes. */
	static Heard through(ServerLevel level, BlockPos from, Direction in) {
		BlockPos.MutableBlockPos at = from.mutable();
		int wall = 0;
		while (wall < DEEP && level.isInWorldBounds(at) && level.isLoaded(at) && isWall(level, at)) {
			wall++;
			at.move(in);
		}
		if (wall >= DEEP || !level.isInWorldBounds(at) || !level.isLoaded(at)) {
			return new Heard(DEEP, 0, 0, false, false, false, false);
		}
		BlockState first = level.getBlockState(at);
		if (!first.getFluidState().isEmpty()) {
			boolean lava = first.getFluidState().is(FluidTags.LAVA);
			return new Heard(wall, 0, 0, false, false, !lava, lava);
		}
		return room(level, at.immutable(), wall);
	}

	private static boolean isWall(ServerLevel level, BlockPos pos) {
		BlockState state = level.getBlockState(pos);
		return state.getFluidState().isEmpty() && !state.getCollisionShape(level, pos).isEmpty();
	}

	/** Goes through a hollow from one of its blocks and takes in what is in it and what stands round it. */
	private static Heard room(ServerLevel level, BlockPos start, int wall) {
		Set<BlockPos> free = new HashSet<>(Set.of(start));
		ArrayDeque<BlockPos> next = new ArrayDeque<>(free);
		boolean lid = false, cage = false, water = false, lava = false;
		AABB box = new AABB(start);
		while (!next.isEmpty() && free.size() < MOST) {
			BlockPos cell = next.removeFirst();
			box = box.minmax(new AABB(cell));
			for (Direction way : Direction.values()) {
				BlockPos to = cell.relative(way);
				if (free.contains(to) || to.distManhattan(start) > REACH * 3 || Math.abs(to.getX() - start.getX()) > REACH || Math.abs(to.getY() - start.getY()) > REACH
					|| Math.abs(to.getZ() - start.getZ()) > REACH || !level.isLoaded(to)) {
					continue;
				}
				BlockState state = level.getBlockState(to);
				if (!state.getFluidState().isEmpty()) {
					water |= state.getFluidState().is(FluidTags.WATER);
					lava |= state.getFluidState().is(FluidTags.LAVA);
				} else if (state.getCollisionShape(level, to).isEmpty()) {
					free.add(to);
					next.add(to);
				} else if (state.hasBlockEntity()) {
					lid |= level.getBlockEntity(to) instanceof BaseContainerBlockEntity;
					cage |= level.getBlockEntity(to) instanceof SpawnerBlockEntity;
				}
			}
		}
		int hearts = level.getEntitiesOfClass(LivingEntity.class, box, body -> body.isAlive() && !body.isSpectator() && !(body instanceof ArmorStand)
			&& (free.contains(body.blockPosition()) || free.contains(body.blockPosition().above()))).size();
		return new Heard(wall, free.size(), hearts, lid, cage, water, lava);
	}
}
