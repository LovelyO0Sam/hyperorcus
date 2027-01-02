
undefined4 FUN_0e079048(uint param_1,int param_2)

{
  int iVar1;
  undefined4 uVar2;
  int extraout_r2;
  int iVar3;
  int extraout_r2_00;
  int extraout_r2_01;
  undefined8 uVar4;
  
  uVar2 = 0;
  if (*(int *)(DAT_0e079054 + 0x404) == 1) {
    if ((param_1 == 0) || (param_2 == 0)) {
      uVar2 = 0xffffffea;
    }
    else {
      iVar1 = DAT_0e079054;
LAB_0e084172:
      do {
        uVar4 = FUN_0e08414c(iVar1,uVar2);
        iVar1 = (int)uVar4;
        *(int *)(iVar1 + 0x410) = extraout_r2;
        iVar3 = extraout_r2;
        if ((int)((ulonglong)uVar4 >> 0x20) == 1) {
          *(undefined4 *)(iVar1 + 0x14) = 1;
          uVar2 = 1;
          if (extraout_r2 != *(int *)(iVar1 + 0x410)) goto LAB_0e084172;
        }
        else {
          while ((int)((ulonglong)uVar4 >> 0x20) != 2) {
            *(undefined4 *)((int)uVar4 + 0x18) = 1;
            if (*(int *)((int)uVar4 + 0x410) == iVar3) goto LAB_0e08418c;
            uVar4 = FUN_0e08414c();
            *(int *)((int)uVar4 + 0x410) = extraout_r2_01;
            iVar3 = extraout_r2_01;
          }
          while (*(undefined4 *)((int)uVar4 + 0x1c) = 1, iVar3 != *(int *)((int)uVar4 + 0x410)) {
            uVar4 = FUN_0e08414c();
            *(int *)((int)uVar4 + 0x410) = extraout_r2_00;
            iVar3 = extraout_r2_00;
          }
        }
LAB_0e08418c:
        uVar2 = (undefined4)((ulonglong)uVar4 >> 0x20);
        iVar1 = (int)uVar4;
      } while (iVar3 + 0x20U < (param_1 | 0x10000000) + param_2);
      FUN_0e08414c();
      uVar2 = 0;
    }
  }
  else {
    uVar2 = 0xfffffff5;
  }
  return uVar2;
}

