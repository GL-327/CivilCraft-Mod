package com.civilcraft.items.ability.campus;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ItemData;
import com.civilcraft.items.Tooltips;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.finds.Finds;
import com.civilcraft.items.ability.finds.OnlyFor;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import com.civilcraft.world.protect.Protection.Query;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Carbon Paper: copies something that was built and shows it again somewhere else, faintly and only to whoever holds the paper. A click on
 * the faint copy puts the blocks there out of their own bag, a few at a time. It gives nobody a block they do not have.
 */
final class CarbonPaper {
	private static final double REACH = 7;
	/** How many blocks one click puts down, and how far from where it points. */
	private static final int AT_ONCE = 8;
	private static final double NEAR = 3.2;

	private static final class Corner {
		private @Nullable ServerLevel level;
		private @Nullable BlockPos first;
	}

	private static final PlayerState<Corner> CORNER = PlayerState.of(Corner::new);

	private CarbonPaper() {
	}

	static void init() {
		Tooltips.addSection(Tooltips.LORE - 1, (stack, item, viewer, out) -> {
			if (item.id().equals(Campus.CARBON)) {
				int blocks = ItemData.of(stack).extra().getIntOr("copy_blocks", 0);
				out.add(Txt.of(blocks == 0 ? "&7The sheet is clean." : "&7On the sheet: &f" + Txt.num(blocks) + " &7blocks"));
			}
		});
	}

	static boolean use(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		Sheet open = Act.of(player, Sheet.class);
		if (open != null) {
			return open.fill();
		}
		BlockHitResult hit = Finds.aimed(player, REACH);
		if (hit == null) {
			return City.refuse(player, "Point at a block.");
		}
		Pattern pattern = Pattern.read(level, ItemData.of(use.stack()).extra());
		if (pattern != null) {
			BlockPos corner = level.getBlockState(hit.getBlockPos()).canBeReplaced() ? hit.getBlockPos() : hit.getBlockPos().relative(hit.getDirection());
			new Sheet(player, pattern.at(corner, player.getDirection())).begin();
			Sfx.playTo(player, SoundEvents.BOOK_PAGE_TURN.value(), 1f, 0.9f);
			return true;
		}
		Corner corner = CORNER.get(player);
		if (corner.first == null || corner.level != level) {
			corner.first = hit.getBlockPos();
			corner.level = level;
			mark(player, hit.getBlockPos());
			City.tell(player, "&fOne corner. &7Now the one across from it.");
			Sfx.playTo(player, SoundEvents.BOOK_PAGE_TURN.value(), 1f, 1.3f);
			return true;
		}
		BlockPos first = corner.first, second = hit.getBlockPos();
		int longest = Math.max(Math.abs(first.getX() - second.getX()), Math.max(Math.abs(first.getY() - second.getY()), Math.abs(first.getZ() - second.getZ()))) + 1;
		if (longest > Pattern.LONGEST) {
			return City.refuse(player, "The sheet is " + Pattern.LONGEST + " blocks long. That is " + longest + ".");
		}
		Pattern copied = Pattern.of(level, first, second, player.getDirection());
		corner.first = null;
		if (copied.blocks().isEmpty()) {
			return City.refuse(player, "There is nothing there to copy.");
		}
		ItemData.editExtra(use.stack(), tag -> {
			copied.write(tag);
			tag.putInt("copy_blocks", copied.blocks().size());
		});
		mark(player, second);
		City.tell(player, "&fCopied &e" + copied.blocks().size() + " &fblocks. &7Click where the first corner goes.");
		Sfx.playTo(player, SoundEvents.UI_CARTOGRAPHY_TABLE_TAKE_RESULT, 1f, 1.1f);
		return true;
	}

	/** Sneaking puts the faint copy away, and the next time it wipes the sheet. */
	static boolean wipe(AbilityUse use) {
		ServerPlayer player = use.player();
		Sheet open = Act.of(player, Sheet.class);
		Corner corner = CORNER.get(player);
		if (open != null) {
			open.finish(false);
			City.tell(player, "&7The copy is put away. It is still on the sheet.");
		} else if (corner.first != null) {
			corner.first = null;
			City.tell(player, "&7That corner does not count.");
		} else if (Pattern.on(ItemData.of(use.stack()).extra())) {
			ItemData.editExtra(use.stack(), tag -> {
				Pattern.wipe(tag);
				tag.remove("copy_blocks");
			});
			City.tell(player, "&fA clean sheet.");
		} else {
			return City.refuse(player, "The sheet is clean already.");
		}
		Sfx.playTo(player, SoundEvents.BOOK_PAGE_TURN.value(), 1f, 0.7f);
		return true;
	}

	private static void mark(ServerPlayer player, BlockPos pos) {
		ParticleOptions dust = Viewers.dust(0x3B4CC8, 1.3f);
		for (int i = 0; i < 12; i++) {
			int along = i / 4, u = i & 1, v = i >> 1 & 1;
			for (double t = 0; t <= 1; t += 0.25) {
				double x = along == 0 ? t : u, y = along == 1 ? t : along == 0 ? u : v, z = along == 2 ? t : v;
				player.level().sendParticles(player, dust, true, true, pos.getX() + x, pos.getY() + y, pos.getZ() + z, 1, 0, 0, 0, 0);
			}
		}
	}

	/** The faint copy as it stands somewhere: what is still missing of it is shown, the lowest courses first. */
	private static final class Sheet extends Act {
		private static final int STAYS = 20 * 60 * 15;
		private static final int LOOKS = 10;
		private static final double FAR = 48;
		private static final int COURSES = 3;
		private static final int MOST = 260;
		private static final float SMALL = 0.62f;
		private static final int INK = 0x5B6CE8;

		private final Map<BlockPos, BlockState> wanted;
		private final Map<BlockPos, BlockDisplayElement> shown = new HashMap<>();
		/** Blocks on their way down, so that no click asks for them twice. */
		private final Set<BlockPos> coming = new HashSet<>();
		private final OnlyFor faint;
		private List<BlockPos> missing = List.of();
		private final AABB box;

		private Sheet(ServerPlayer owner, Map<BlockPos, BlockState> wanted) {
			super(owner);
			this.wanted = wanted;
			BlockPos some = wanted.keySet().iterator().next();
			AABB all = new AABB(some);
			for (BlockPos pos : wanted.keySet()) {
				all = all.minmax(new AABB(pos));
			}
			box = all;
			faint = new OnlyFor(owner, Vec3.atLowerCornerOf(some)).show();
			at = Vec3.atLowerCornerOf(some);
			look();
			tellNeeds();
		}

		private final Vec3 at;

		@Override
		protected boolean step(int age) {
			if (!Finds.carries(owner, Campus.CARBON)) {
				return false;
			}
			if (age % LOOKS == 0) {
				look();
				if (missing.isEmpty() && coming.isEmpty()) {
					City.tell(owner, "&fThat is all of it.");
					Sfx.playTo(owner, SoundEvents.PLAYER_LEVELUP, 0.6f, 1.6f);
					return false;
				}
				if (box.getCenter().distanceTo(owner.position()) > FAR + 24) {
					City.tell(owner, "&7The copy is too far away and folds up.");
					return false;
				}
				if (Viewers.bedrock(owner)) {
					dots();
				}
			}
			faint.tick();
			return age < STAYS;
		}

		private boolean isMissing(BlockPos pos, BlockState state) {
			return !coming.contains(pos) && !Pattern.stands(level.getBlockState(pos), state);
		}

		/** Works out what is missing and shows the lowest courses of it. */
		private void look() {
			List<BlockPos> now = new ArrayList<>();
			int low = Integer.MIN_VALUE, courses = 0;
			for (Map.Entry<BlockPos, BlockState> each : wanted.entrySet()) {
				if (!level.isLoaded(each.getKey()) || !isMissing(each.getKey(), each.getValue())) {
					continue;
				}
				if (each.getKey().getY() != low) {
					low = each.getKey().getY();
					if (++courses > COURSES) {
						break;
					}
				}
				now.add(each.getKey());
			}
			if (now.size() > MOST) {
				now.sort(Comparator.comparingDouble(pos -> pos.distToCenterSqr(owner.position())));
				now = new ArrayList<>(now.subList(0, MOST));
			}
			missing = now;
			Set<BlockPos> stay = new HashSet<>(now);
			shown.entrySet().removeIf(entry -> {
				if (stay.contains(entry.getKey())) {
					return false;
				}
				faint.remove(entry.getValue());
				return true;
			});
			for (BlockPos pos : now) {
				shown.computeIfAbsent(pos, key -> {
					Vec3 off = Vec3.atLowerCornerOf(key).subtract(at).add((1 - SMALL) / 2, (1 - SMALL) / 2, (1 - SMALL) / 2);
					return faint.add(Displays.viewRange(Displays.fullBright(Displays.block(wanted.get(key), Xf.at(off).scale(SMALL))), 1.2f));
				});
			}
		}

		private void dots() {
			missing.stream().sorted(Comparator.comparingDouble(pos -> pos.distToCenterSqr(owner.position()))).limit(70)
				.forEach(pos -> level.sendParticles(owner, Viewers.dust(INK, 1.4f), true, true, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, 2, 0.12, 0.12, 0.12, 0));
		}

		/** What of it the bag does not hold, once, when the copy is set up. */
		private void tellNeeds() {
			Map<Item, Integer> needs = new LinkedHashMap<>();
			wanted.forEach((pos, state) -> {
				if (isMissing(pos, state) && !goesWithAnother(state)) {
					needs.merge(state.getBlock().asItem(), cost(state), Integer::sum);
				}
			});
			int all = needs.values().stream().mapToInt(Integer::intValue).sum();
			List<String> lacks = new ArrayList<>();
			needs.entrySet().stream().sorted(Map.Entry.<Item, Integer>comparingByValue().reversed()).forEach(each -> {
				int have = owner.getInventory().countItem(each.getKey());
				if (have < each.getValue() && !owner.isCreative()) {
					lacks.add("&f" + (each.getValue() - have) + " " + new ItemStack(each.getKey()).getHoverName().getString());
				}
			});
			Txt.send(owner, "&7It takes &f" + Txt.num(all) + " &7blocks. " + (lacks.isEmpty() ? "You have all of them with you." : "You still need " + String.join("&7, ", lacks.subList(0, Math.min(8, lacks.size())))
				+ (lacks.size() > 8 ? " &7and " + (lacks.size() - 8) + " more kinds." : "&7.")));
			City.tell(owner, "&fClick the faint blocks to fill them in. &7Sneak and click to put the copy away.");
		}

		/** The missing block somebody points at, or null. A wall in front of it hides it. */
		private @Nullable BlockPos aimed() {
			Vec3 eye = owner.getEyePosition(), end = eye.add(owner.getLookAngle().scale(REACH));
			BlockHitResult wall = Finds.aimed(owner, REACH);
			double least = wall == null ? REACH + 1 : wall.getLocation().distanceTo(eye) + 0.6;
			BlockPos best = null;
			for (BlockPos pos : missing) {
				Optional<Vec3> touch = new AABB(pos).deflate(0.12).clip(eye, end);
				if (touch.isPresent() && touch.get().distanceTo(eye) < least) {
					least = touch.get().distanceTo(eye);
					best = pos;
				}
			}
			return best;
		}

		boolean fill() {
			look();
			BlockPos aim = aimed();
			if (aim == null) {
				return City.refuse(owner, "Point at one of the faint blocks.");
			}
			if (!Protection.allow(owner, Action.PLACE, aim)) {
				return false;
			}
			List<BlockPos> near = missing.stream().filter(pos -> pos.closerThan(aim, NEAR) && pos.closerToCenterThan(owner.getEyePosition(), REACH + 2))
				// What hangs or leans on something goes last, when what it needs may stand already.
				.sorted(Comparator.<BlockPos>comparingInt(pos -> wanted.get(pos).canSurvive(level, pos) ? 0 : 1).thenComparingInt(pos -> pos.equals(aim) ? 0 : 1)
					.thenComparingInt(BlockPos::getY).thenComparingDouble(pos -> pos.distSqr(aim))).toList();
			int put = 0;
			String lacks = null;
			boolean blocked = false;
			Map<Item, Integer> taken = new HashMap<>();
			for (BlockPos pos : near) {
				if (put >= AT_ONCE) {
					break;
				}
				BlockState state = wanted.get(pos);
				if (goesWithAnother(state)) {
					continue;
				}
				Item item = state.getBlock().asItem();
				int held = owner.isCreative() ? 64 : owner.getInventory().countItem(item) - taken.getOrDefault(item, 0);
				if (held < cost(state)) {
					lacks = lacks == null ? new ItemStack(item).getHoverName().getString() : lacks;
				} else if (!level.getBlockState(pos).canBeReplaced() || Protection.evaluate(Query.block(Action.PLACE, owner, pos)).denied()) {
					blocked = true;
				} else {
					taken.merge(item, cost(state), Integer::sum);
					coming.add(pos);
					int turn = put++;
					Tasks.later(1 + turn, () -> put(pos, state, turn));
				}
			}
			look();
			return put > 0 || City.refuse(owner, lacks != null ? "You have no " + lacks + " with you." : blocked ? "Something is in the way there." : "That goes up with its other half.");
		}

		private void put(BlockPos pos, BlockState state, int turn) {
			coming.remove(pos);
			if (isOver() || owner.level() != level || !owner.isAlive()) {
				return;
			}
			ItemStack from = owner.isCreative() ? new ItemStack(state.getBlock().asItem(), 2) : find(owner.getInventory(), state.getBlock().asItem(), cost(state));
			if (from == null || !(from.getItem() instanceof BlockItem block) || !level.getBlockState(pos).canBeReplaced()) {
				return;
			}
			// The way the game puts a block down, so that everything that watches for that sees it, and then the way the paper has it.
			BlockHitResult click = new BlockHitResult(Vec3.atCenterOf(pos), Direction.UP, pos, false);
			boolean second = cost(state) == 2;
			if (!block.place(new BlockPlaceContext(level, owner, InteractionHand.MAIN_HAND, from, click)).consumesAction()) {
				return;
			}
			if (second) {
				from.consume(1, owner);
			}
			if (level.getBlockState(pos).is(state.getBlock()) && state.canSurvive(level, pos)) {
				level.setBlock(pos, Block.updateFromNeighbourShapes(state, level, pos), Block.UPDATE_ALL);
				BlockState above = wanted.get(pos.above());
				if (above != null && above.is(state.getBlock()) && goesWithAnother(above)) {
					level.setBlock(pos.above(), above, Block.UPDATE_ALL);
				}
			}
			Vec3 middle = Vec3.atCenterOf(pos);
			state.getSounds(level).placeSound().ifPresent(sound -> Sfx.play(level, middle, sound.value(), 0.6f, 0.9f + turn * 0.05f));
			level.sendParticles(ParticleTypes.END_ROD, middle.x, middle.y, middle.z, 3, 0.25, 0.25, 0.25, 0.02);
		}

		private static @Nullable ItemStack find(Inventory bag, Item item, int count) {
			for (int slot = 0; slot < bag.getContainerSize(); slot++) {
				ItemStack stack = bag.getItem(slot);
				if (stack.is(item) && stack.getCount() >= count) {
					return stack;
				}
			}
			return null;
		}

		private static int cost(BlockState state) {
			return state.getValueOrElse(BlockStateProperties.SLAB_TYPE, SlabType.BOTTOM) == SlabType.DOUBLE ? 2 : 1;
		}

		/** The upper half of a door or a tall flower. It is there as soon as the lower one is. */
		private static boolean goesWithAnother(BlockState state) {
			return state.getValueOrElse(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.LOWER) == DoubleBlockHalf.UPPER;
		}

		@Override
		protected void end(boolean cut) {
			faint.close();
		}
	}
}
