
undefined4 FUN_0e080382(uint param_1,int param_2)

{
  uint uVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  int extraout_r2;
  int iVar5;
  int extraout_r2_00;
  int extraout_r2_01;
  undefined8 uVar6;
  
  uVar1 = param_1 & 0xffffffe0;
  iVar4 = (param_2 + 0x1f + param_1 & 0xffffffe0) - uVar1;
  uVar3 = 2;
  if (*(int *)(DAT_0e07909c + 0x404) == 1) {
    if ((uVar1 == 0) || (iVar4 == 0)) {
      uVar3 = 0xffffffea;
    }
    else {
      iVar2 = DAT_0e07909c;
LAB_0e0841de:
      do {
        uVar6 = FUN_0e0841b8(iVar2,uVar3);
        iVar2 = (int)uVar6;
        *(int *)(iVar2 + 0x410) = extraout_r2;
        iVar5 = extraout_r2;
        if ((int)((ulonglong)uVar6 >> 0x20) == 1) {
          *(undefined4 *)(iVar2 + 0x14) = 1;
          uVar3 = 1;
          if (extraout_r2 != *(int *)(iVar2 + 0x410)) goto LAB_0e0841de;
        }
        else {
          while ((int)((ulonglong)uVar6 >> 0x20) != 2) {
            *(undefined4 *)((int)uVar6 + 0x18) = 1;
            if (*(int *)((int)uVar6 + 0x410) == iVar5) goto LAB_0e0841f8;
            uVar6 = FUN_0e0841b8();
            *(int *)((int)uVar6 + 0x410) = extraout_r2_01;
            iVar5 = extraout_r2_01;
          }
          while (*(undefined4 *)((int)uVar6 + 0x1c) = 1, iVar5 != *(int *)((int)uVar6 + 0x410)) {
            uVar6 = FUN_0e0841b8();
            *(int *)((int)uVar6 + 0x410) = extraout_r2_00;
            iVar5 = extraout_r2_00;
          }
        }
LAB_0e0841f8:
        uVar3 = (undefined4)((ulonglong)uVar6 >> 0x20);
        iVar2 = (int)uVar6;
      } while (iVar5 + 0x20U < (uVar1 | 0x10000000) + iVar4);
      FUN_0e0841b8();
      uVar3 = 0;
    }
  }
  else {
    uVar3 = 0xfffffff5;
  }
  return uVar3;
}

