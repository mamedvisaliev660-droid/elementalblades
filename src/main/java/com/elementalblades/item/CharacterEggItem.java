package com.elementalblades.item;

import com.elementalblades.entity.CharacterEntity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnReason;
import net.minecraft.item.Item;
import net.minecraft.item.ItemUseContext;
import net.minecraft.util.ActionResultType;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraft.world.server.ServerWorld;

import java.util.function.Supplier;

public class CharacterEggItem extends Item {

    private final Supplier<EntityType<CharacterEntity>> type;

    public CharacterEggItem(Supplier<EntityType<CharacterEntity>> type, Item.Properties properties) {
        super(properties);
        this.type = type;
    }

    @Override
    public ActionResultType useOn(ItemUseContext context) {
        World world = context.getLevel();
        if (world instanceof ServerWorld) {
            BlockPos pos = context.getClickedPos().relative(context.getClickedFace());
            type.get().spawn((ServerWorld) world, context.getItemInHand(), context.getPlayer(),
                    pos, SpawnReason.SPAWN_EGG, true, false);
            if (context.getPlayer() == null || !context.getPlayer().isCreative()) {
                context.getItemInHand().shrink(1);
            }
        }
        return ActionResultType.sidedSuccess(world.isClientSide());
    }
}
