
undefined4 FUN_0e0728c4(int param_1)

{
  undefined1 *puVar1;
  int iVar2;
  
  *DAT_0e072994 = 0;
  *DAT_0e072998 = 0;
  puVar1 = DAT_0e0729a0;
  if ((param_1 == 1) || (param_1 == 2)) {
    *DAT_0e07299c = (char)param_1;
  }
  else if (param_1 == 4) {
    *DAT_0e07299c = 4;
    iVar2 = DAT_0e0729a4;
    *(int *)(puVar1 + 4) = DAT_0e0729a4;
    if (*(code **)(iVar2 + 3) == (code *)0x0) {
      *(undefined4 *)(puVar1 + 4) = 0;
      return 0;
    }
    iVar2 = (**(code **)(iVar2 + 3))(DAT_0e0729a8);
    if (iVar2 == 1) {
      *puVar1 = 4;
      FUN_0e068c18();
      if (*(code **)(*(int *)(puVar1 + 4) + 0x17) != (code *)0x0) {
        (**(code **)(*(int *)(puVar1 + 4) + 0x17))
                  (*(undefined1 *)((uint)*(byte *)(DAT_0e0729ac + 4) * 0xe9 + DAT_0e0729ac + 0x56));
      }
      if (*(code **)(*(int *)(puVar1 + 4) + 0x1b) != (code *)0x0) {
        (**(code **)(*(int *)(puVar1 + 4) + 0x1b))
                  (*(undefined1 *)((uint)*(byte *)(DAT_0e0729ac + 4) * 0xe9 + DAT_0e0729ac + 0x5b));
      }
      if (*(code **)(*(int *)(puVar1 + 4) + 0x23) != (code *)0x0) {
        (**(code **)(*(int *)(puVar1 + 4) + 0x23))
                  (*(undefined1 *)((uint)*(byte *)(DAT_0e0729ac + 4) * 0xe9 + DAT_0e0729ac + 0x58));
      }
      if (*(code **)(*(int *)(puVar1 + 4) + 0x27) != (code *)0x0) {
        (**(code **)(*(int *)(puVar1 + 4) + 0x27))
                  (*(undefined1 *)((uint)*(byte *)(DAT_0e0729ac + 4) * 0xe9 + DAT_0e0729ac + 0x5c));
      }
      if (*(code **)(*(int *)(puVar1 + 4) + 0x1f) != (code *)0x0) {
        (**(code **)(*(int *)(puVar1 + 4) + 0x1f))
                  (*(undefined1 *)((uint)*(byte *)(DAT_0e0729ac + 4) * 0xe9 + DAT_0e0729ac + 0x57));
      }
      if (*(code **)(*(int *)(puVar1 + 4) + 0x2b) != (code *)0x0) {
        (**(code **)(*(int *)(puVar1 + 4) + 0x2b))(0);
      }
    }
  }
  return 1;
}

