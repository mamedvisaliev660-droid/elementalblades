package com.elementalblades.item;

import com.elementalblades.registry.ModItemGroup;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Rarity;
import net.minecraft.particles.IParticleData;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.text.ITextComponent;
import net.minecraft.util.text.TextFormatting;
import net.minecraft.util.text.TranslationTextComponent;
import net.minecraft.world.World;
import net.minecraft.world.server.ServerWorld;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

import javax.annotation.Nullable;
import java.util.List;

/** Магические предметы (не мечи). */
public abstract class RelicItem extends Item {

    protected RelicItem() {
        super(new Item.Properties().tab(ModItemGroup.TAB).rarity(Rarity.EPIC).durability(500));
    }

    protected abstract void castAbility(ServerWorld world, PlayerEntity player);

    protected abstract IParticleData hitParticle();

    @Override
    public ActionResult<ItemStack> use(World world, PlayerEntity player, Hand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) {
            return ActionResult.fail(stack);
        }
        player.getCooldowns().addCooldown(this, 60);
        if (world instanceof ServerWorld) {
            castAbility((ServerWorld) world, player);
            stack.hurtAndBreak(1, player, p -> p.broadcastBreakEvent(hand));
        }
        return ActionResult.sidedSuccess(stack, world.isClientSide());
    }

    @Override
    public boolean hurtEnemy(ItemStack stack, LivingEntity target, LivingEntity attacker) {
        if (target.level instanceof ServerWorld) {
            ((ServerWorld) target.level).sendParticles(hitParticle(), target.getX(),
                    target.getY() + target.getBbHeight() * 0.6D, target.getZ(),
                    40, 0.4D, 0.4D, 0.4D, 0.05D);
        }
        return true;
    }

    @Override
    @OnlyIn(Dist.CLIENT)
    public void appendHoverText(ItemStack stack, @Nullable World world,
                                List<ITextComponent> tooltip, ITooltipFlag flag) {
        tooltip.add(new TranslationTextComponent(getDescriptionId() + ".desc")
                .withStyle(TextFormatting.GRAY));
        tooltip.add(new TranslationTextComponent(getDescriptionId() + ".lore")
                .withStyle(TextFormatting.DARK_PURPLE, TextFormatting.ITALIC));
    }
}
