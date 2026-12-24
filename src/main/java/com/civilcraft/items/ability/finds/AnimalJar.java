package com.civilcraft.items.ability.finds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ItemData;
import com.civilcraft.items.Tooltips;
import com.civilcraft.items.ability.Clicks;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.TagValueInput;
import net.minecraft.world.level.storage.TagValueOutput;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Jar with Air Holes: takes one animal along, whole, with its name, its fleece and its trades. It takes nothing that belongs to somebody
 * else, nothing in a claim where its holder could not hurt it either and nothing that this mod put there for a purpose.
 */
final class AnimalJar {
	private static final String ANIMAL = "animal";
	private static final String NAME = "animal_name";
	/** What an animal is written down with at most. A horse with full saddlebags is under a tenth of it. */
	private static final int MOST_BYTES = 200_000;

	private AnimalJar() {
	}

	static void init() {
		Clicks.on(Finds.JAR, (player, creature) -> true);
		Tooltips.addSection(Tooltips.LORE - 1, (stack, item, viewer, out) -> {
			if (item.id().equals(Finds.JAR)) {
				String name = inside(stack);
				out.add(Txt.of(name == null ? "&7It is empty." : "&7Inside: &f" + name));
			}
		});
	}

	/** What sits in this jar, or null. */
	static @Nullable String inside(ItemStack stack) {
		CompoundTag extra = ItemData.of(stack).extra();
		return extra.contains(ANIMAL) ? extra.getStringOr(NAME, "something") : null;
	}

	static boolean use(AbilityUse use) {
		ServerPlayer player = use.player();
		if (inside(use.stack()) != null) {
			return letOut(player, use.stack());
		}
		LivingEntity target = use.context().target();
		return target == null ? City.refuse(player, "It is empty. Click an animal with it.") : take(player, use.stack(), target);
	}

	private static boolean take(ServerPlayer player, ItemStack jar, LivingEntity target) {
		String why = refusal(player, target);
		if (why != null) {
			return City.refuse(player, why);
		}
		if (!Protection.allow(player, Action.BREAK, target.blockPosition())) {
			return false;
		}
		ServerLevel level = player.level();
		TagValueOutput out = TagValueOutput.createWithContext(ProblemReporter.DISCARDING, level.registryAccess());
		if (!target.save(out)) {
			return City.refuse(player, "It will not go in.");
		}
		CompoundTag animal = out.buildResult();
		// It is somebody new when it comes out, or a copied jar would hold a creature the world already has.
		animal.remove("UUID");
		if (animal.sizeInBytes() > MOST_BYTES) {
			return City.refuse(player, "It carries too much to fit.");
		}
		String name = Mobs.plainName(target);
		Vec3 at = target.position().add(0, target.getBbHeight() / 2, 0);
		target.discard();
		ItemData.editExtra(jar, tag -> {
			tag.put(ANIMAL, animal);
			tag.putString(NAME, name);
		});
		jar.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
		level.sendParticles(ParticleTypes.POOF, at.x, at.y, at.z, 12, 0.3, 0.3, 0.3, 0.02);
		Sfx.play(level, at, SoundEvents.BOTTLE_FILL, 1f, 0.8f);
		City.tell(player, "&f" + name + " &7is in the jar.");
		return true;
	}

	/** Why it cannot be taken along, or null when it can. */
	static @Nullable String refusal(ServerPlayer player, LivingEntity target) {
		if (!(target instanceof Mob mob) || !Protection.isKept(mob)) {
			return "Only animals and villagers go in.";
		}
		if (mob.isInvulnerable() || mob.isNoAi() || !mob.entityTags().isEmpty()) {
			return "That one is needed where it is.";
		}
		if (mob instanceof OwnableEntity owned && owned.getOwnerReference() != null && owned.getOwner() != player) {
			return "That one belongs to somebody.";
		}
		if (mob.isVehicle() || mob.isPassenger()) {
			return "One at a time.";
		}
		return mob.isLeashed() ? "Take the lead off first." : null;
	}

	private static boolean letOut(ServerPlayer player, ItemStack jar) {
		BlockHitResult hit = Finds.aimed(player);
		if (hit == null) {
			return City.refuse(player, "Point at the ground to let it out.");
		}
		ServerLevel level = player.level();
		BlockPos cell = level.getBlockState(hit.getBlockPos()).getCollisionShape(level, hit.getBlockPos()).isEmpty() ? hit.getBlockPos() : hit.getBlockPos().relative(hit.getDirection());
		if (!Protection.allow(player, Action.PLACE, cell)) {
			return false;
		}
		CompoundTag animal = ItemData.of(jar).extra().getCompoundOrEmpty(ANIMAL).copy();
		Vec3 feet = new Vec3(cell.getX() + 0.5, hit.getDirection() == net.minecraft.core.Direction.UP ? hit.getLocation().y : cell.getY(), cell.getZ() + 0.5);
		Entity made = EntityType.loadEntityRecursive(TagValueInput.create(ProblemReporter.DISCARDING, level.registryAccess(), animal), level, EntitySpawnReason.BUCKET, entity -> {
			entity.snapTo(feet.x, feet.y, feet.z, player.getYRot() + 180, 0);
			return entity;
		});
		if (made == null) {
			return City.refuse(player, "It will not come out here.");
		}
		if (!level.noCollision(made)) {
			return City.refuse(player, "It would not fit there.");
		}
		if (!level.addFreshEntity(made)) {
			return City.refuse(player, "It will not come out here.");
		}
		String name = inside(jar);
		ItemData.editExtra(jar, tag -> {
			tag.remove(ANIMAL);
			tag.remove(NAME);
		});
		jar.remove(DataComponents.ENCHANTMENT_GLINT_OVERRIDE);
		level.sendParticles(ParticleTypes.POOF, feet.x, feet.y + 0.5, feet.z, 12, 0.3, 0.3, 0.3, 0.02);
		Sfx.play(level, feet, SoundEvents.BOTTLE_EMPTY, 1f, 0.8f);
		City.tell(player, "&f" + name + " &7is out.");
		return true;
	}
}
