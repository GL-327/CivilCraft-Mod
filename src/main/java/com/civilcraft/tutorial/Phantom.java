package com.civilcraft.tutorial;

import com.civilcraft.CivilCraft;
import com.civilcraft.vfx.Clickable;
import eu.pb4.polymer.virtualentity.api.elements.SimpleEntityElement;
import eu.pb4.polymer.virtualentity.api.elements.VirtualElement;
import java.lang.reflect.Field;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Bodies for Bedrock players. Geyser leaves item and block displays out, so what a Java player sees as a display is a plain entity
 * for them: a name that hangs in the air, a dropped item or a mob. Like the displays they exist in packets only, so nothing can hurt
 * them, push them or leave them behind.
 */
final class Phantom {
	private static final @Nullable EntityDataAccessor<ItemStack> ITEM = item();

	private Phantom() {
	}

	/** A name over a spot. It hangs on an armour stand nobody sees. */
	static SimpleEntityElement sign(Component text) {
		SimpleEntityElement stand = plain(EntityTypes.ARMOR_STAND);
		stand.setInvisible(true);
		stand.getSyncedData().set(ArmorStand.DATA_CLIENT_FLAGS, (byte) (ArmorStand.CLIENT_FLAG_MARKER | ArmorStand.CLIENT_FLAG_SMALL));
		stand.setCustomName(text);
		stand.setCustomNameVisible(true);
		return stand;
	}

	/** A thing that turns in the air the way a dropped one does. */
	static SimpleEntityElement thing(ItemStack stack) {
		SimpleEntityElement thing = plain(EntityTypes.ITEM);
		show(thing, stack);
		return thing;
	}

	/** Swaps what a {@link #thing} shows. */
	static void show(SimpleEntityElement thing, ItemStack stack) {
		if (ITEM != null) {
			thing.getSyncedData().set(ITEM, stack);
		}
	}

	/** A creature with a name over it that answers a tap. */
	static SimpleEntityElement creature(EntityType<?> type, Component name, Clickable.Handler click) {
		SimpleEntityElement creature = plain(type);
		creature.setCustomName(name);
		creature.setCustomNameVisible(true);
		creature.setInteractionHandler(new VirtualElement.InteractionHandler() {
			@Override
			public void interact(ServerPlayer player, InteractionHand hand, Vec3 pos, boolean usingSecondaryAction) {
				if (hand == InteractionHand.MAIN_HAND) {
					click.click(player, false);
				}
			}

			@Override
			public void attack(ServerPlayer player) {
				click.click(player, true);
			}
		});
		return creature;
	}

	private static SimpleEntityElement plain(EntityType<?> type) {
		SimpleEntityElement element = new SimpleEntityElement(type);
		element.setNoGravity(true);
		element.setSilent(true);
		return element;
	}

	/** Which item a dropped one shows is private in vanilla. Without it the things are left out and the words beside them stay. */
	private static @Nullable EntityDataAccessor<ItemStack> item() {
		try {
			Field field = ItemEntity.class.getDeclaredField("DATA_ITEM");
			field.setAccessible(true);
			@SuppressWarnings("unchecked")
			EntityDataAccessor<ItemStack> accessor = (EntityDataAccessor<ItemStack>) field.get(null);
			return accessor;
		} catch (ReflectiveOperationException | RuntimeException e) {
			CivilCraft.LOGGER.warn("The tutorial will show Bedrock players no turning items: {}", e.toString());
			return null;
		}
	}
}
