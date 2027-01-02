
void FUN_0e069ed4(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  code *pcVar3;
  int iVar4;
  undefined1 uVar5;
  byte bVar6;
  int iVar7;
  int iVar8;
  int iVar9;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  int extraout_r2;
  int extraout_r2_00;
  int extraout_r2_01;
  int extraout_r2_02;
  int extraout_r2_03;
  byte *pbVar10;
  int *piVar11;
  int iVar12;
  
  iVar2 = DAT_0e06a064;
  uVar1 = DAT_0e06a060;
  do {
    while( true ) {
      FUN_0e07d7f0(uVar1,param_2,0xffffffff,0xffffffff,param_4);
      iVar7 = FUN_0e08031e(DAT_0e06a068);
      pcVar3 = DAT_0e06a074;
      if (iVar7 != 1) break;
      FUN_0e06c068(*(undefined1 *)((uint)*(byte *)(DAT_0e06a06c + 4) * 0xe9 + DAT_0e06a06c + 0x1b));
      param_2 = extraout_r1;
    }
    iVar7 = 0;
    pbVar10 = DAT_0e06a070;
    do {
      if ((*pbVar10 != 0) && (1 < *pbVar10 - 0x10)) {
        iVar12 = iVar7 * 0xc + iVar2;
        bVar6 = pbVar10[6];
        *(undefined1 *)(iVar12 + 10) = 1;
        (*pcVar3)(bVar6,0x1c);
        if (*pbVar10 == 3) {
          iVar8 = FUN_0e08031e(DAT_0e06a078);
          iVar4 = DAT_0e06a07c;
          iVar9 = DAT_0e06a07c + 8;
          *(uint *)(DAT_0e06a07c + (1 - iVar8) * 4) = (uint)*(byte *)(iVar12 + 10);
          FUN_0e08033e(iVar9);
          FUN_0e08033e(iVar4 + 0xc,1);
        }
      }
      iVar7 = iVar7 + 1;
      pbVar10 = pbVar10 + 7;
    } while (iVar7 != 0xb);
    iVar12 = FUN_0e08031e(DAT_0e06a080);
    iVar7 = DAT_0e06a084;
    if (iVar12 == 1) {
      iVar12 = *DAT_0e06a088;
      if (iVar12 != 0) {
        piVar11 = (int *)*DAT_0e06a08c;
        if (piVar11 != (int *)0x0) {
          uVar5 = FUN_0e069b00(*(undefined1 *)(iVar12 + 1),*(undefined1 *)(iVar12 + 2));
          *(undefined1 *)(iVar7 + (uint)*(byte *)(extraout_r2 + 6)) = uVar5;
          iVar12 = *piVar11 + (uint)*(byte *)(extraout_r2 + 5) * 4;
          *(uint *)(iVar12 + 0x510) = *(uint *)(iVar12 + 0x510) & 0xfffcffff;
          iVar12 = *piVar11 + (uint)*(byte *)(extraout_r2 + 5) * 4;
          *(uint *)(iVar12 + 0x510) = *(uint *)(iVar12 + 0x510) | 0x30000;
          *(int *)(*piVar11 + 0x354) = 1 << *(sbyte *)(extraout_r2 + 5);
        }
      }
      iVar12 = *DAT_0e06a090;
      if (iVar12 != 0) {
        piVar11 = (int *)*DAT_0e06a094;
        if (piVar11 != (int *)0x0) {
          uVar5 = FUN_0e069b00(*(undefined1 *)(iVar12 + 1),*(undefined1 *)(iVar12 + 2));
          *(undefined1 *)(iVar7 + (uint)*(byte *)(extraout_r2_00 + 6)) = uVar5;
          iVar12 = *piVar11 + (uint)*(byte *)(extraout_r2_00 + 5) * 4;
          *(uint *)(iVar12 + 0x510) = *(uint *)(iVar12 + 0x510) & 0xfffcffff;
          iVar12 = *piVar11 + (uint)*(byte *)(extraout_r2_00 + 5) * 4;
          *(uint *)(iVar12 + 0x510) = *(uint *)(iVar12 + 0x510) | 0x30000;
          *(int *)(*piVar11 + 0x354) = 1 << *(sbyte *)(extraout_r2_00 + 5);
        }
      }
    }
    else {
      FUN_0e08031e(DAT_0e06a080);
    }
    bVar6 = FUN_0e069b00(*(undefined1 *)(*DAT_0e06a098 + 1),*(undefined1 *)(*DAT_0e06a098 + 2));
    *(byte *)(iVar7 + (uint)*(byte *)(extraout_r2_01 + 6)) = bVar6 ^ 1;
    bVar6 = FUN_0e069b00(*(undefined1 *)(*DAT_0e06a09c + 1),*(undefined1 *)(*DAT_0e06a09c + 2));
    *(byte *)(iVar7 + (uint)*(byte *)(extraout_r2_02 + 6)) = bVar6 ^ 1;
    bVar6 = FUN_0e069b00(*(undefined1 *)(*DAT_0e06a0a0 + 1),*(undefined1 *)(*DAT_0e06a0a0 + 2));
    *(byte *)(iVar7 + (uint)*(byte *)(extraout_r2_03 + 6)) = bVar6 ^ 1;
    FUN_0e06c02c();
    param_2 = extraout_r1_00;
  } while( true );
}

