package com.civilcraft.items.ability.finds;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import com.civilcraft.world.protect.Protection.Query;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Spare Span: a bridge that lays itself out ahead of its owner, holds for half a minute and takes itself up again from where it began. */
final class Span extends Act {
	static final int LONG = 24;
	static final int STANDS = 600;
	private static final int WARNS = 100;
	private static final double HALF = 1;

	private final List<List<BlockPos>> rows;
	private int laid;
	private int gone;

	private Span(ServerPlayer owner, List<List<BlockPos>> rows) {
		super(owner);
		this.rows = rows;
	}

	static boolean lay(AbilityUse use) {
		ServerPlayer player = use.player();
		Vec3 way = player.getLookAngle().multiply(1, 0, 1);
		way = way.lengthSqr() < 1.0e-4 ? Vec3.directionFromRotation(0, player.getYRot()) : way.normalize();
		List<List<BlockPos>> rows = plan(player, player.position(), way);
		if (rows.isEmpty()) {
			// Whoever stands on ground where they may not build is told that and not that there is no gap.
			BlockPos kept = kept(player, player.position(), way);
			return kept == null ? City.refuse(player, "There is nothing here to cross.") : Protection.allow(player, Action.PLACE, kept);
		}
		Span old = Act.of(player, Span.class);
		if (old != null) {
			old.finish(false);
		}
		new Span(player, rows).begin();
		return true;
	}

	/** The free cells under a way of three wide, one list for each block of its length. It ends where it meets the other side. */
	static List<List<BlockPos>> plan(ServerPlayer player, Vec3 from, Vec3 way) {
		ServerLevel level = player.level();
		int y = (int) Math.floor(from.y - 0.01);
		Vec3 across = new Vec3(-way.z, 0, way.x);
		List<List<BlockPos>> rows = new ArrayList<>();
		Set<BlockPos> seen = new HashSet<>();
		int shut = 0;
		boolean began = false;
		for (int i = 0; i < LONG && shut < 2; i++) {
			List<BlockPos> row = new ArrayList<>();
			boolean open = false;
			for (double half = 0; half < 1; half += 0.5) {
				for (double side = -HALF; side <= HALF; side += 0.5) {
					Vec3 at = from.add(way.scale(i + half + 0.3)).add(across.scale(side));
					BlockPos pos = new BlockPos((int) Math.floor(at.x), y, (int) Math.floor(at.z));
					if (!seen.add(pos)) {
						continue;
					}
					if (free(player, level, pos)) {
						row.add(pos);
						open = true;
					}
				}
			}
			began |= open;
			shut = began && !open ? shut + 1 : 0;
			if (open) {
				rows.add(row);
			}
		}
		return rows;
	}

	private static boolean free(ServerPlayer player, ServerLevel level, BlockPos pos) {
		return open(level, pos) && !Protection.evaluate(Query.block(Action.PLACE, player, pos)).denied();
	}

	/** Whether a board fits there: air or still water that nothing on loan stands in. */
	private static boolean open(ServerLevel level, BlockPos pos) {
		if (!level.isInWorldBounds(pos) || Loans.isOut(level, pos)) {
			return false;
		}
		BlockState there = level.getBlockState(pos);
		return there.isAir() || there.is(Blocks.WATER) && there.getFluidState().isSource();
	}

	/** The first gap ahead that is somebody's, or null. */
	private static @Nullable BlockPos kept(ServerPlayer player, Vec3 from, Vec3 way) {
		for (int i = 0; i < LONG; i++) {
			Vec3 at = from.add(way.scale(i + 0.3));
			BlockPos pos = BlockPos.containing(at.x, from.y - 0.01, at.z);
			if (open(player.level(), pos)) {
				return free(player, player.level(), pos) ? null : pos;
			}
		}
		return null;
	}

	private static BlockState board(ServerLevel level, BlockPos pos, int row) {
		return (row % 4 == 0 ? Blocks.DARK_OAK_SLAB : Blocks.SPRUCE_SLAB).defaultBlockState().setValue(SlabBlock.TYPE, SlabType.TOP)
			.setValue(SlabBlock.WATERLOGGED, level.getFluidState(pos).is(FluidTags.WATER));
	}

	@Override
	protected boolean step(int age) {
		if (laid < rows.size()) {
			List<BlockPos> row = rows.get(laid);
			row.removeIf(pos -> !free(owner, level, pos) || !Loans.put(level, pos, board(level, pos, laid)));
			if (!row.isEmpty()) {
				Sfx.play(level, Vec3.atCenterOf(row.getFirst()), City.sound("block.wood.place"), 0.8f, 0.8f + laid * 0.02f);
			}
			laid++;
			if (laid == rows.size()) {
				Loans.write();
			}
		}
		if (age == STANDS - WARNS) {
			City.tell(owner, "&eThe span is taken up in 5 seconds.");
		}
		if (age >= STANDS - WARNS && age % 10 == 0) {
			for (int i = gone; i < rows.size(); i += 3) {
				creak(rows.get(i));
			}
		}
		if (age >= STANDS && gone < rows.size()) {
			take(rows.get(gone++));
		}
		return gone < rows.size();
	}

	private void creak(List<BlockPos> row) {
		if (!row.isEmpty()) {
			Vec3 at = Vec3.atCenterOf(row.getFirst());
			level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SPRUCE_SLAB.defaultBlockState()), at.x, at.y + 0.6, at.z, 3, 0.8, 0.1, 0.8, 0.05);
		}
	}

	private void take(List<BlockPos> row) {
		creak(row);
		if (!row.isEmpty()) {
			Sfx.play(level, Vec3.atCenterOf(row.getFirst()), City.sound("block.wood.break"), 0.7f, 0.9f);
		}
		row.forEach(pos -> Loans.back(level, pos));
	}

	@Override
	protected void end(boolean cut) {
		for (int i = gone; i < laid; i++) {
			rows.get(i).forEach(pos -> Loans.back(level, pos));
		}
		Loans.write();
	}
}
