
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Removing unreachable block (ram,0x0e088e5a) */
/* WARNING: Removing unreachable block (ram,0x0e088e82) */
/* WARNING: Removing unreachable block (ram,0x0e088eaa) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e088cd4(undefined4 param_1,uint param_2)

{
  undefined1 uVar1;
  undefined2 uVar2;
  undefined2 *puVar3;
  undefined1 unaff_r4;
  int unaff_r5;
  char in_OV;
  int in_stack_00000110;
  int in_stack_00000174;
  uint in_stack_000001a0;
  undefined1 in_stack_000001d0;
  
  *(undefined1 *)(unaff_r5 + 0xf) = unaff_r4;
  uVar1 = (undefined1)(param_2 >> 0x18);
  *(undefined1 *)(in_stack_00000110 + 0x10) = uVar1;
  if (in_OV != '\0') {
    *(undefined1 *)(param_2 + 0x12) = uVar1;
    unaff_r5 = in_stack_00000174;
  }
  *(int *)((param_2 >> 0x18) + 0x7c) = unaff_r5;
  puVar3 = (undefined2 *)(in_stack_000001a0 >> 0x18);
  if (in_OV != '\0') {
    *(undefined1 *)(*(ushort *)(in_stack_000001a0 + 0x36) + 0x11) = in_stack_000001d0;
    puVar3 = (undefined2 *)&DAT_0000000e;
    _DAT_0000000e = 0xe;
  }
  uVar2 = SUB42(puVar3,0);
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
  *puVar3 = uVar2;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

