
void FUN_0e08a560(uint param_1,undefined4 param_2,undefined4 param_3)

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
  if ((*DAT_0e08a6f8 == 0) || (*(byte *)(*DAT_0e08a6f8 + 6) != param_1)) {
    if ((*DAT_0e08a700 == 0) || (*(byte *)(*DAT_0e08a700 + 6) != param_1)) {
      if (*(byte *)(*DAT_0e08a708 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a70c + -0x140;
        iVar3 = DAT_0e08a70c;
      }
      else if (*(byte *)(*DAT_0e08a710 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a714 + -0x170;
        iVar3 = DAT_0e08a714;
      }
      else if (*(byte *)(*DAT_0e08a718 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a71c + -0x200;
        iVar3 = DAT_0e08a71c;
      }
      else if (*(byte *)(*DAT_0e08a720 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a724 + -0x230;
        iVar3 = DAT_0e08a724;
      }
      else if (*(byte *)(*DAT_0e08a728 + 6) == param_1) {
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a72c + -0x260;
        iVar3 = DAT_0e08a72c;
      }
      else {
        if (*(byte *)(*DAT_0e08a730 + 6) != param_1) {
          return;
        }
        if (unaff_r5 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(unaff_r5 * 0x7a12 + 999,0,1000,0,iVar3);
        }
        iVar1 = DAT_0e08a734 + -0x290;
        iVar3 = DAT_0e08a734;
      }
      (*DAT_0e08f26c)(iVar1,iVar3,(int)uVar4,(int)((ulonglong)uVar4 >> 0x20));
      return;
    }
    puVar2 = DAT_0e08a704;
  }
  else {
    puVar2 = DAT_0e08a6fc;
  }
  if ((code *)*puVar2 == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e08a598. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)*puVar2)();
  return;
}

