
undefined4 FUN_0e03d2e0(void)

{
  uint *puVar1;
  byte *pbVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  uint uVar6;
  int iVar7;
  uint uVar8;
  int iVar9;
  char cVar10;
  undefined8 uVar11;
  int local_2c;
  uint local_28;
  undefined4 uStack_24;
  byte local_20;
  uint local_1c;
  
  puVar1 = DAT_0e03d3ec;
  uVar8 = *DAT_0e03d3ec;
  if ((*(uint *)(DAT_0e03d3e8 + 0x90) & 0xffff) >> 8 < uVar8) {
    uVar4 = 0xffffffff;
  }
  else {
    uVar11 = FUN_0e03d200(0);
    *(undefined4 *)((int)((ulonglong)uVar11 >> 0x20) + 0xc0) = DAT_0e03d3f0;
    uVar6 = (uint)uVar11;
    while (pbVar2 = DAT_0e03d3f4, uVar8 != uVar6) {
      iVar3 = FUN_0e03d048(uVar6,puVar1[1] + uVar6 * 0x10);
      uVar6 = iVar3 + 1;
    }
    *DAT_0e03d3f4 = (byte)uVar8;
    iVar3 = FUN_0e03c9c0(&local_2c);
    uVar8 = DAT_0e03d3f8;
    for (iVar9 = 0; iVar5 = DAT_0e03d3e8, iVar3 != iVar9; iVar9 = iVar9 + 1) {
      iVar5 = iVar9 * 0x10;
      iVar7 = local_2c + iVar9 * 0x10;
      uVar6 = *(uint *)(iVar7 + 0xc) & uVar8;
      if (uVar6 == 0x200000) {
        local_28 = *(uint *)(iVar7 + 4);
        uStack_24 = *(undefined4 *)(local_2c + iVar5);
        cVar10 = '\x02';
        local_20 = 1;
        local_1c = *(int *)(iVar7 + 8) + -1 + (local_28 & 0xffffffe0) & 0xffffffe0;
LAB_0e03d376:
        local_20 = local_20 | cVar10 << 5;
        iVar5 = FUN_0e03d07c(*pbVar2,&local_28);
        if (iVar5 < 0) {
          return 0xffffffea;
        }
        *pbVar2 = *pbVar2 + 1;
      }
      else {
        if (uVar6 == 0x400000) {
          local_28 = *(uint *)(iVar7 + 4);
          uStack_24 = *(undefined4 *)(local_2c + iVar5);
          cVar10 = '\0';
          local_20 = 2;
          local_1c = *(int *)(iVar7 + 8) + -1 + (local_28 & 0xffffffe0) & 0xffffffe0;
          goto LAB_0e03d376;
        }
        if (uVar6 == 0x100000) {
          local_28 = *(uint *)(iVar7 + 4);
          uStack_24 = *(undefined4 *)(local_2c + iVar5);
          local_20 = 1;
          cVar10 = '\x01';
          local_1c = *(int *)(iVar7 + 8) + -1 + (local_28 & 0xffffffe0) & 0xffffffe0;
          goto LAB_0e03d376;
        }
      }
    }
    for (uVar8 = (uint)*pbVar2; (int)uVar8 < (int)((*(uint *)(iVar5 + 0x90) & 0xffff) >> 8);
        uVar8 = uVar8 + 1) {
      *(uint *)(iVar5 + 0x98) = uVar8;
      *(undefined4 *)(iVar5 + 0xa0) = 0;
    }
    FUN_0e03d1e8();
    uVar4 = 0;
  }
  return uVar4;
}

