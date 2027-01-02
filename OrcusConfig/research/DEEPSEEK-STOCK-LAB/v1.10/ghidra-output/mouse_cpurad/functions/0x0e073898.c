
void FUN_0e073898(void)

{
  int iVar1;
  undefined1 *puVar2;
  undefined4 *puVar3;
  undefined4 *puVar4;
  undefined4 *puVar5;
  undefined4 *puVar7;
  undefined4 *puVar6;
  undefined4 *puVar8;
  undefined4 uVar9;
  undefined4 uStack_7e;
  undefined2 local_7a [8];
  undefined1 auStack_6a [6];
  undefined4 uStack_64;
  undefined4 local_5c;
  undefined4 uStack_58;
  undefined4 uStack_54;
  undefined4 uStack_50;
  undefined4 local_4c;
  undefined4 uStack_48;
  undefined4 uStack_44;
  undefined4 uStack_40;
  
  iVar1 = DAT_0e073940;
  puVar3 = &uStack_7e;
  puVar6 = DAT_0e07393c;
  do {
    puVar5 = puVar6 + 1;
    puVar8 = puVar3 + 1;
    *puVar3 = *puVar6;
    puVar3 = puVar8;
    puVar6 = puVar5;
  } while (puVar5 != DAT_0e07393c + 5);
  *(undefined2 *)puVar8 = *(undefined2 *)puVar5;
  puVar8 = (undefined4 *)(DAT_0e073940 + 0x18);
  auStack_6a._2_4_ = *puVar8;
  uStack_64 = *(undefined4 *)(DAT_0e073940 + 0x1c);
  local_5c = *(undefined4 *)(DAT_0e073940 + 0x24);
  uStack_58 = *(undefined4 *)(DAT_0e073940 + 0x28);
  uStack_54 = *(undefined4 *)(DAT_0e073940 + 0x2c);
  uStack_50 = *(undefined4 *)(DAT_0e073940 + 0x30);
  local_4c = *(undefined4 *)(DAT_0e073940 + 0x34);
  uStack_48 = *(undefined4 *)(DAT_0e073940 + 0x38);
  uStack_44 = *(undefined4 *)(DAT_0e073940 + 0x3c);
  uStack_40 = *(undefined4 *)(DAT_0e073940 + 0x40);
  uVar9 = *(undefined4 *)(DAT_0e073940 + 0x20);
  FUN_0e088668(DAT_0e073940,DAT_0e073944,0x50);
  puVar3 = (undefined4 *)(iVar1 + 2);
  puVar6 = &uStack_7e;
  do {
    puVar7 = puVar6 + 1;
    puVar4 = puVar3 + 1;
    *puVar3 = *puVar6;
    puVar5 = DAT_0e073948;
    puVar3 = puVar4;
    puVar6 = puVar7;
  } while (puVar7 != (undefined4 *)auStack_6a);
  *(undefined2 *)puVar4 = *(undefined2 *)puVar7;
  *puVar8 = auStack_6a._2_4_;
  *(undefined4 *)(iVar1 + 0x1c) = uStack_64;
  *puVar5 = local_5c;
  puVar5[1] = uStack_58;
  puVar5[2] = uStack_54;
  puVar5[3] = uStack_50;
  puVar5[4] = local_4c;
  puVar5[5] = uStack_48;
  puVar5[6] = uStack_44;
  puVar5[7] = uStack_40;
  puVar2 = DAT_0e07394c;
  *(undefined4 *)(iVar1 + 0x20) = uVar9;
  *puVar2 = 1;
  FUN_0e07381c(4,0);
  return;
}

