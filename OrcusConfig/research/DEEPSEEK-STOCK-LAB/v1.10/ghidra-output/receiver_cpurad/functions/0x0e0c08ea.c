
void FUN_0e0c08ea(int param_1,int param_2,int param_3)

{
  ushort uVar1;
  byte bVar2;
  byte bVar3;
  int iVar4;
  undefined4 *puVar5;
  uint uVar6;
  undefined4 *puVar7;
  int iVar8;
  int iVar9;
  int iVar10;
  
  iVar10 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  iVar9 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  FUN_0e0c072a();
  iVar8 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  puVar7 = *(undefined4 **)(*(int *)(param_1 + 4) + 0x10);
  *puVar7 = *(undefined4 *)(iVar8 + 0xb0);
  puVar7[2] = *(undefined4 *)(iVar8 + 0xb4);
  puVar7[3] = *(undefined4 *)(iVar8 + 0xb8);
  puVar7[6] = *(undefined4 *)(iVar8 + 0xbc);
  puVar7[9] = *(undefined4 *)(iVar8 + 0xc0);
  puVar7[10] = *(undefined4 *)(iVar8 + 0xc4);
  puVar7[0x17] = *(undefined4 *)(iVar8 + 0xd0);
  for (uVar6 = 1; uVar6 < *(byte *)(iVar8 + 0x36e); uVar6 = uVar6 + 1 & 0xff) {
    puVar7[uVar6 + 0x40] = *(undefined4 *)(iVar8 + uVar6 * 4 + 0xd0);
  }
  if (param_2 == 0) {
    puVar7[0x201] = *(undefined4 *)(iVar8 + 0x114);
  }
  iVar4 = 0;
  puVar5 = (undefined4 *)(iVar8 + 0x124);
  puVar7[0x204] = *(undefined4 *)(iVar8 + 0x118);
  puVar7[0x205] = *(undefined4 *)(iVar8 + 0x11c);
  puVar7[0x207] = *(undefined4 *)(iVar8 + 0x120);
  do {
    uVar6 = (3 << (iVar4 << 1 & 0xffU) & *(uint *)(iVar8 + 0x2a8)) >> (iVar4 << 1 & 0xffU);
    if (uVar6 < 2) {
      puVar7[iVar4 * 8 + 0x244] = puVar5[0x10];
      puVar7[iVar4 * 8 + 0x245] = puVar5[0x20];
      puVar7[(iVar4 + 0x48) * 8] = *puVar5;
      if (uVar6 == 0) {
LAB_0e0c09ac:
        puVar7[iVar4 * 8 + 0x2c4] = puVar5[0x40];
        puVar7[iVar4 * 8 + 0x2c5] = puVar5[0x50];
        puVar7[(iVar4 + 0x58) * 8] = puVar5[0x30];
      }
    }
    else if (uVar6 == 2) goto LAB_0e0c09ac;
    iVar4 = iVar4 + 1;
    puVar5 = puVar5 + 1;
    if (iVar4 == 0x10) {
      *(byte *)(iVar9 + 0x36a) = *(byte *)(iVar9 + 0x36a) & 0xef;
      FUN_0e0bf9de(param_1,0);
      FUN_0e0bfaba(param_1,2,0);
      if (param_2 != 0) {
        FUN_0e0c0320(1);
        *(uint *)(iVar10 + 0x804) = *(uint *)(iVar10 + 0x804) & 0xfffffffe;
      }
      if (param_3 == 0) {
        if (*(int *)(iVar9 + 0xa8) != 0) {
          thunk_FUN_0e0c279a(iVar9 + 0x90,2);
        }
        if (*(int *)(iVar9 + 0xac) != 0) {
          thunk_FUN_0e0c279a(iVar9 + 0x90,8);
        }
      }
      else {
        FUN_0e0c01e2();
        FUN_0e0c01e2((int *)(iVar9 + 0xac));
        FUN_0e0c0280(param_1);
      }
      while (uVar1 = *(ushort *)(iVar9 + 0x342), uVar1 != 0) {
        bVar3 = (byte)uVar1;
        bVar2 = (byte)(uVar1 >> 8);
        *(ushort *)(iVar9 + 0x342) =
             uVar1 & ~(ushort)(1 << LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) <<
                                                              1 | bVar3 >> 2 & 1) << 1 |
                                                            bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1)
                                                           << 1 | bVar3 >> 5 & 1) << 1 |
                                                         bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18
                                            | (uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1)
                                                                << 1 | bVar2 >> 2 & 1) << 1 |
                                                              bVar2 >> 3 & 1) << 1 | bVar2 >> 4 & 1)
                                                             << 1 | bVar2 >> 5 & 1) << 1 |
                                                           bVar2 >> 6 & 1) << 1 | bVar2 >> 7) <<
                                              0x10));
        FUN_0e0c0256(*(undefined4 *)(param_1 + 4));
      }
      return;
    }
  } while( true );
}

