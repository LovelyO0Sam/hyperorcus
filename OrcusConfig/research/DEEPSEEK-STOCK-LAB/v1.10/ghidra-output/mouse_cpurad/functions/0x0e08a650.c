
void FUN_0e08a650(uint param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  undefined4 *puVar2;
  int iVar3;
  int unaff_r5;
  undefined1 unaff_r6;
  undefined8 uVar4;
  
  *(undefined1 *)(unaff_r5 + 0x15) = unaff_r6;
  *(undefined4 *)(unaff_r5 + 0x60) = param_3;
  iVar3 = *(int *)(unaff_r5 + 0x74);
  *(char *)(iVar3 + 0x11) = (char)unaff_r5;
  if ((*DAT_0e08a7e8 == 0) || (*(byte *)(*DAT_0e08a7e8 + 6) != param_1)) {
    if ((*DAT_0e08a7f0 == 0) || (*(byte *)(*DAT_0e08a7f0 + 6) != param_1)) {
      if (*(byte *)(*DAT_0e08a7f8 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a7fc + -0x140;
        iVar3 = DAT_0e08a7fc;
      }
      else if (*(byte *)(*DAT_0e08a800 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a804 + -0x170;
        iVar3 = DAT_0e08a804;
      }
      else if (*(byte *)(*DAT_0e08a808 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a80c + -0x200;
        iVar3 = DAT_0e08a80c;
      }
      else if (*(byte *)(*DAT_0e08a810 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a814 + -0x230;
        iVar3 = DAT_0e08a814;
      }
      else if (*(byte *)(*DAT_0e08a818 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a81c + -0x260;
        iVar3 = DAT_0e08a81c;
      }
      else {
        if (*(byte *)(*DAT_0e08a820 + 6) != param_1) {
          return;
        }
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a824 + -0x290;
        iVar3 = DAT_0e08a824;
      }
      (*DAT_0e08f30c)(iVar1,iVar3,(int)uVar4,(int)((ulonglong)uVar4 >> 0x20));
      return;
    }
    puVar2 = DAT_0e08a7f4;
  }
  else {
    puVar2 = DAT_0e08a7ec;
  }
  if ((code *)*puVar2 == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e08a688. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)*puVar2)();
  return;
}

