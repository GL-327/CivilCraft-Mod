package com.civilcraft.items.ability.finds;

import com.civilcraft.core.Ids;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.Clicks;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.List;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import org.jspecify.annotations.Nullable;

/**
 * What the finds of the server world have in common: their ids and one place that starts them all. Each kind of place out there keeps
 * one thing in its chests that lies nowhere else and is not sold. They are for getting about, for building and for keeping a farm, and
 * hardly any of them is for fighting.
 */
public final class Finds {
	public static final String WICK = "keepers_wick";
	public static final String CUP = "well_cup";
	public static final String SPAN = "spare_span";
	public static final String TWIN = "twin_bell";
	public static final String STEP = "last_step";
	public static final String JAR = "air_hole_jar";
	public static final String SCALES = "honest_scales";
	public static final String STAMP = "proof_stamp";
	public static final String STOP = "doorstop";
	public static final String TWINE = "surveyors_twine";
	public static final String STRAP = "this_way_up";
	public static final String NOTICE = "closure_notice";
	public static final String HAND = "spare_hand";
	public static final String CARD = "range_card";
	public static final String LIGHT = "pocket_of_light";
	public static final String KEYS = "porters_keys";

	public static final List<String> ALL = List.of(WICK, CUP, SPAN, TWIN, STEP, JAR, SCALES, STAMP, STOP, TWINE, STRAP, NOTICE, HAND, CARD, LIGHT, KEYS);

	private static boolean ready;

	private Finds() {
	}

	public static void init() {
		if (ready) {
			return;
		}
		ready = true;
		Act.listen();
		Clicks.once(ALL.toArray(String[]::new));
		Loans.init();
		Twins.init();
		AnimalJar.init();
		Scales.init();
		ProofStamp.init();
		Strap.init();
		Notices.init();
		SpareHand.init();
		RangeCard.init();
		LightPouch.init();
		PortersKeys.init();
	}

	public static boolean lightLamp(AbilityUse use) {
		return Lamp.light(use);
	}

	public static boolean pour(AbilityUse use) {
		return StandingWater.pour(use);
	}

	public static boolean span(AbilityUse use) {
		return Span.lay(use);
	}

	/** For the things that work by being carried. */
	public static boolean carried(AbilityUse use) {
		return false;
	}

	public static boolean stepUp(AbilityUse use) {
		return AirSteps.step(use);
	}

	public static boolean jar(AbilityUse use) {
		return AnimalJar.use(use);
	}

	public static boolean weigh(AbilityUse use) {
		return Scales.weigh(use);
	}

	public static boolean stamp(AbilityUse use) {
		return ProofStamp.use(use);
	}

	public static boolean washStamp(AbilityUse use) {
		return ProofStamp.wash(use);
	}

	public static boolean hold(AbilityUse use) {
		return Doorstop.hold(use);
	}

	public static boolean peg(AbilityUse use) {
		return Twine.peg(use);
	}

	public static boolean lift(AbilityUse use) {
		return Strap.use(use);
	}

	public static boolean post(AbilityUse use) {
		return Notices.post(use);
	}

	public static boolean leaveLight(AbilityUse use) {
		return LightPouch.use(use);
	}

	public static boolean takeLight(AbilityUse use) {
		return LightPouch.takeBack(use);
	}

	public static boolean letIn(AbilityUse use) {
		return PortersKeys.use(use);
	}

	/** The block somebody points at, or null when it is out of reach. */
	public static @Nullable BlockHitResult aimed(ServerPlayer player) {
		return aimed(player, player.blockInteractionRange());
	}

	public static @Nullable BlockHitResult aimed(ServerPlayer player, double range) {
		return player.pick(range, 1, false) instanceof BlockHitResult hit && hit.getType() == HitResult.Type.BLOCK ? hit : null;
	}

	/** Whether they have it with them, in the hand or anywhere in the bag. */
	public static boolean carries(ServerPlayer player, String id) {
		Inventory bag = player.getInventory();
		for (int slot = 0; slot < bag.getContainerSize(); slot++) {
			if (id.equals(CustomItems.idOf(bag.getItem(slot)))) {
				return true;
			}
		}
		return false;
	}

	/** One of the pieces of models/item/finds, which {@code tools/finds_props.py} makes. Its middle stands where the transform says. */
	public static ItemDisplayElement piece(String name, Xf xf) {
		ItemStack stack = new ItemStack(Items.PAPER);
		stack.set(DataComponents.ITEM_MODEL, Ids.of("finds/" + name));
		return Displays.item(stack, xf);
	}
}
